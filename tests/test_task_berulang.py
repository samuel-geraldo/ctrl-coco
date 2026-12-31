"""Tes task berulang (#169): harian, mingguan, bulanan."""
import sqlite3
from datetime import datetime

import pytest
import shiboken6
from PySide6.QtCore import QDateTime

from ctrlcoco import data, db
from ctrlcoco.form_task import FormTambahTask
from ctrlcoco.form_ubah_task import FormUbahTask

NOW = datetime(2026, 3, 10, 9, 30)


# --- deadline berikutnya ---

@pytest.mark.parametrize(
    "deadline, pengulangan, sekarang, harapan",
    [
        ("2026-03-10 17:00", "harian", datetime(2026, 3, 10, 9, 0), "2026-03-11 17:00"),
        ("2026-03-10 17:00", "mingguan", datetime(2026, 3, 10, 9, 0), "2026-03-17 17:00"),
        ("2026-03-10 17:00", "bulanan", datetime(2026, 3, 10, 9, 0), "2026-04-10 17:00"),
        # Telat beberapa hari: dimajukan sampai lewat dari sekarang, tidak menumpuk.
        ("2026-03-05 17:00", "harian", datetime(2026, 3, 10, 9, 0), "2026-03-10 17:00"),
        ("2026-03-05 17:00", "harian", datetime(2026, 3, 10, 18, 0), "2026-03-11 17:00"),
        ("2026-02-01 08:00", "mingguan", datetime(2026, 3, 10, 9, 0), "2026-03-15 08:00"),
        # Tepat sama dengan sekarang belum dianggap lewat: dimajukan sekali lagi.
        ("2026-03-09 09:30", "harian", datetime(2026, 3, 10, 9, 30), "2026-03-11 09:30"),
        # Bulanan: hari terakhir bulan bila bulan berikutnya lebih pendek.
        ("2026-01-31 23:59", "bulanan", datetime(2026, 1, 31, 10, 0), "2026-02-28 23:59"),
        ("2028-01-31 23:59", "bulanan", datetime(2028, 1, 31, 10, 0), "2028-02-29 23:59"),
        ("2026-12-15 10:00", "bulanan", datetime(2026, 12, 15, 9, 0), "2027-01-15 10:00"),
        # Tanggal asli tetap dipakai, jadi tidak bergeser: 31 Jan -> (Feb) -> 31 Mar.
        ("2026-01-31 23:59", "bulanan", datetime(2026, 3, 1, 0, 0), "2026-03-31 23:59"),
    ],
)
def test_deadline_berikutnya(deadline, pengulangan, sekarang, harapan):
    assert data.deadline_berikutnya(deadline, pengulangan, sekarang) == harapan


def test_deadline_berikutnya_menolak_pengulangan_tak_dikenal():
    with pytest.raises(ValueError, match="Pengulangan"):
        data.deadline_berikutnya("2026-03-10 17:00", "tahunan", NOW)


# --- menyimpan ---

def test_task_berulang_tersimpan(conn):
    area = data.add_area(conn, "Kantor")
    task_id = data.add_task(
        conn, area, "Laporan mingguan", "2026-03-13 16:00", now=NOW, pengulangan="mingguan"
    )
    t = data.list_tasks(conn)[0]
    assert t["id"] == task_id
    assert t["pengulangan"] == "mingguan"
    assert t["dari_task_id"] is None


def test_task_biasa_tanpa_pengulangan(conn):
    area = data.add_area(conn, "Kantor")
    data.add_task(conn, area, "Rapat", "2026-03-13 16:00", now=NOW)
    assert data.list_tasks(conn)[0]["pengulangan"] is None


def test_task_berulang_wajib_punya_deadline(conn):
    area = data.add_area(conn, "Kantor")
    with pytest.raises(ValueError, match="Task berulang wajib punya deadline"):
        data.add_task(conn, area, "Laporan", None, now=NOW, pengulangan="harian")
    with pytest.raises(ValueError, match="Task berulang wajib punya deadline"):
        data.simpan_task_baru(conn, "Kantor", "Laporan", "", now=NOW, pengulangan="harian")
    assert data.list_tasks(conn) == []


def test_pengulangan_tak_dikenal_ditolak_python_dan_database(conn):
    area = data.add_area(conn, "Kantor")
    with pytest.raises(ValueError, match="Pengulangan"):
        data.add_task(conn, area, "Laporan", "2026-03-13 16:00", now=NOW, pengulangan="tahunan")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO task (area_id, title, deadline, created_at, pengulangan)"
            " VALUES (?, 'x', '2026-03-13 16:00', '2026-03-10 09:30', 'tahunan')",
            (area,),
        )


def test_simpan_task_baru_dengan_pengulangan(conn):
    data.simpan_task_baru(conn, "Kantor", "Backup", "2026-03-10 17:00", now=NOW,
                          pengulangan="harian")
    assert data.list_tasks(conn)[0]["pengulangan"] == "harian"


# --- selesai membuat task berikutnya ---

def test_selesai_membuat_task_berikutnya(conn):
    area = data.add_area(conn, "Kantor")
    pertama = data.add_task(
        conn, area, "Laporan mingguan", "2026-03-13 16:00", now=NOW, pengulangan="mingguan"
    )
    selesai = datetime(2026, 3, 13, 15, 0)
    data.complete_task(conn, pertama, now=selesai)

    todo = data.list_tasks(conn, "todo")
    assert len(todo) == 1
    baru = todo[0]
    assert baru["id"] != pertama
    assert (baru["area_id"], baru["title"]) == (area, "Laporan mingguan")
    assert baru["deadline"] == "2026-03-20 16:00"
    assert baru["pengulangan"] == "mingguan"
    assert baru["dari_task_id"] == pertama
    assert baru["created_at"] == "2026-03-13 15:00"
    assert data.list_tasks(conn, "done")[0]["id"] == pertama


def test_selesai_task_biasa_tidak_membuat_task_baru(conn):
    area = data.add_area(conn, "Kantor")
    task_id = data.add_task(conn, area, "Rapat", "2026-03-13 16:00", now=NOW)
    data.complete_task(conn, task_id, now=NOW)
    assert data.list_tasks(conn, "todo") == []


def test_selesai_dua_kali_tidak_membuat_dua_task(conn):
    area = data.add_area(conn, "Kantor")
    task_id = data.add_task(conn, area, "Backup", "2026-03-10 17:00", now=NOW,
                            pengulangan="harian")
    data.complete_task(conn, task_id, now=NOW)
    data.complete_task(conn, task_id, now=NOW)
    assert len(data.list_tasks(conn, "todo")) == 1


def test_selesai_telat_tidak_menumpuk(conn):
    area = data.add_area(conn, "Kantor")
    task_id = data.add_task(conn, area, "Backup", "2026-03-01 17:00", now=NOW,
                            pengulangan="harian")
    data.complete_task(conn, task_id, now=datetime(2026, 3, 10, 18, 0))
    todo = data.list_tasks(conn, "todo")
    assert [t["deadline"] for t in todo] == ["2026-03-11 17:00"]


def test_rantai_tiga_kali(conn):
    area = data.add_area(conn, "Kantor")
    task_id = data.add_task(conn, area, "Backup", "2026-03-10 17:00", now=NOW,
                            pengulangan="harian")
    for hari in (10, 11, 12):
        data.complete_task(conn, task_id, now=datetime(2026, 3, hari, 16, 0))
        task_id = data.list_tasks(conn, "todo")[0]["id"]
    assert data.list_tasks(conn, "todo")[0]["deadline"] == "2026-03-13 17:00"
    assert len(data.list_tasks(conn, "done")) == 3


def selesaikan_tepat_waktu(conn, kali):
    """Selesaikan task 'todo' satu-satunya pada jam deadline-nya; kembalikan deadline baru."""
    hasil = []
    for _ in range(kali):
        t = data.list_tasks(conn, "todo")[0]
        data.complete_task(conn, t["id"], now=datetime.strptime(t["deadline"], data.TIME_FORMAT))
        hasil.append(data.list_tasks(conn, "todo")[0]["deadline"])
    return hasil


def test_bulanan_kembali_ke_tanggal_asal_setelah_bulan_pendek(conn):
    # #176: 28 Feb hanya karena Februari pendek, jadi Maret kembali ke tanggal 31.
    area = data.add_area(conn, "Kantor")
    data.add_task(conn, area, "Gaji", "2026-01-31 09:00", now=NOW, pengulangan="bulanan")
    assert selesaikan_tepat_waktu(conn, 4) == [
        "2026-02-28 09:00", "2026-03-31 09:00", "2026-04-30 09:00", "2026-05-31 09:00",
    ]


def test_bulanan_tanggal_30_kembali_ke_30(conn):
    area = data.add_area(conn, "Kantor")
    data.add_task(conn, area, "Sewa", "2026-01-30 09:00", now=NOW, pengulangan="bulanan")
    assert selesaikan_tepat_waktu(conn, 3) == [
        "2026-02-28 09:00", "2026-03-30 09:00", "2026-04-30 09:00",
    ]


def test_bulanan_yang_sejak_awal_tanggal_28_tetap_28(conn):
    area = data.add_area(conn, "Kantor")
    data.add_task(conn, area, "Pulsa", "2026-02-28 09:00", now=NOW, pengulangan="bulanan")
    assert selesaikan_tepat_waktu(conn, 1) == ["2026-03-28 09:00"]


def test_bulanan_menghormati_deadline_yang_diubah(conn):
    area = data.add_area(conn, "Kantor")
    data.add_task(conn, area, "Gaji", "2026-01-31 09:00", now=NOW, pengulangan="bulanan")
    selesaikan_tepat_waktu(conn, 1)
    kedua = data.list_tasks(conn, "todo")[0]["id"]
    data.ubah_task(conn, kedua, "Kantor", "Gaji", "2026-02-25 09:00", "bulanan")
    assert selesaikan_tepat_waktu(conn, 2) == ["2026-03-25 09:00", "2026-04-25 09:00"]


# --- batal selesai ---

def test_batal_selesai_menghapus_task_berikutnya(conn):
    area = data.add_area(conn, "Kantor")
    task_id = data.add_task(conn, area, "Backup", "2026-03-10 17:00", now=NOW,
                            pengulangan="harian")
    data.complete_task(conn, task_id, now=NOW)
    data.batalkan_selesai(conn, task_id)

    todo = data.list_tasks(conn, "todo")
    assert [t["id"] for t in todo] == [task_id]
    assert todo[0]["deadline"] == "2026-03-10 17:00"


def test_batal_selesai_membiarkan_task_berikutnya_yang_sudah_selesai(conn):
    area = data.add_area(conn, "Kantor")
    pertama = data.add_task(conn, area, "Backup", "2026-03-10 17:00", now=NOW,
                            pengulangan="harian")
    data.complete_task(conn, pertama, now=NOW)
    kedua = data.list_tasks(conn, "todo")[0]["id"]
    data.complete_task(conn, kedua, now=datetime(2026, 3, 11, 9, 0))

    data.batalkan_selesai(conn, pertama)

    ada = {t["id"]: t["status"] for t in data.list_tasks(conn)}
    assert ada[pertama] == "todo"
    assert ada[kedua] == "done"


# --- ubah task ---

def test_ubah_task_mengatur_dan_menghapus_pengulangan(conn):
    data.simpan_task_baru(conn, "Kantor", "Laporan", "2026-03-13 16:00", now=NOW)
    task_id = data.list_tasks(conn)[0]["id"]

    data.ubah_task(conn, task_id, "Kantor", "Laporan", "2026-03-13 16:00", "bulanan")
    assert data.list_tasks(conn)[0]["pengulangan"] == "bulanan"

    data.ubah_task(conn, task_id, "Kantor", "Laporan", "2026-03-13 16:00", None)
    assert data.list_tasks(conn)[0]["pengulangan"] is None


def test_ubah_task_berulang_tanpa_deadline_ditolak(conn):
    data.simpan_task_baru(conn, "Kantor", "Laporan", "2026-03-13 16:00", now=NOW)
    task_id = data.list_tasks(conn)[0]["id"]
    with pytest.raises(ValueError, match="Task berulang wajib punya deadline"):
        data.ubah_task(conn, task_id, "Kantor", "Laporan", None, "harian")


def test_daftar_todo_membawa_pengulangan(conn):
    data.simpan_task_baru(conn, "Kantor", "Backup", "2026-03-10 17:00", now=NOW,
                          pengulangan="harian")
    assert data.list_todo_untuk_selesai(conn)[0]["pengulangan"] == "harian"


# --- database ---

def database_v3(tmp_path):
    """Database versi 3 sungguhan: tabel task tanpa kolom pengulangan, berisi data."""
    c = sqlite3.connect(tmp_path / "v3.db")
    c.executescript(
        f"""
        {db._buat_area()};
        CREATE TABLE task (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            area_id      INTEGER NOT NULL REFERENCES area(id),
            title        TEXT NOT NULL,
            deadline     TEXT,
            status       TEXT NOT NULL DEFAULT 'todo' CHECK (status IN ('todo', 'done')),
            created_at   TEXT NOT NULL,
            completed_at TEXT
        );
        {db._buat_daily_log()};
        {db.SQL_VIEW_TASK_SELESAI};
        INSERT INTO area (name) VALUES ('Kantor');
        INSERT INTO task (area_id, title, deadline, created_at)
            VALUES (1, 'Laporan', '2026-03-13 16:00', '2026-03-10 09:30');
        PRAGMA user_version = 3;
        """
    )
    c.commit()
    c.close()
    return tmp_path / "v3.db"


def test_database_v3_dinaikkan_ke_v4_tanpa_kehilangan_data(tmp_path):
    c = db.connect(database_v3(tmp_path))
    db.init_db(c)
    assert c.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION == 4
    t = data.list_tasks(c)[0]
    assert (t["title"], t["deadline"], t["pengulangan"], t["dari_task_id"]) == (
        "Laporan", "2026-03-13 16:00", None, None
    )
    data.ubah_task(c, t["id"], "Kantor", "Laporan", "2026-03-13 16:00", "mingguan")
    assert data.list_tasks(c)[0]["pengulangan"] == "mingguan"
    c.close()


def test_init_db_berulang_aman(conn):
    db.init_db(conn)
    db.init_db(conn)
    kolom = [r[1] for r in conn.execute("PRAGMA table_info(task)")]
    assert kolom.count("pengulangan") == 1


# --- form ---

@pytest.fixture
def form_tambah(app, conn):
    data.add_area(conn, "Kantor")
    f = FormTambahTask(conn, jam=lambda: NOW)
    f.show()
    yield f
    if shiboken6.isValid(f):
        f.close()


def test_form_tambah_punya_pilihan_ulangi(form_tambah):
    combo = form_tambah.ulangi_combo
    assert [combo.itemText(i) for i in range(combo.count())] == [
        "Tidak", "Setiap hari", "Setiap minggu", "Setiap bulan"
    ]
    assert [combo.itemData(i) for i in range(combo.count())] == [
        None, "harian", "mingguan", "bulanan"
    ]
    assert combo.currentIndex() == 0


def test_form_tambah_menyimpan_task_berulang(form_tambah, conn):
    form_tambah.area_combo.setEditText("Kantor")
    form_tambah.judul_edit.setText("Laporan mingguan")
    form_tambah.tanpa_deadline_check.setChecked(False)
    form_tambah.deadline_edit.setDateTime(QDateTime(datetime(2026, 3, 13, 16, 0)))
    form_tambah.ulangi_combo.setCurrentIndex(2)
    form_tambah.tombol_simpan.click()
    t = data.list_tasks(conn)[0]
    assert (t["deadline"], t["pengulangan"]) == ("2026-03-13 16:00", "mingguan")


def test_form_tambah_berulang_tanpa_deadline_menampilkan_error(form_tambah, conn):
    form_tambah.area_combo.setEditText("Kantor")
    form_tambah.judul_edit.setText("Backup")
    form_tambah.ulangi_combo.setCurrentIndex(1)
    form_tambah.tombol_simpan.click()
    assert form_tambah.isVisible()
    assert "Task berulang wajib punya deadline" in form_tambah.error_label.text()
    assert data.list_tasks(conn) == []


def test_form_ubah_mengisi_dan_menyimpan_pengulangan(app, conn):
    data.simpan_task_baru(conn, "Kantor", "Backup", "2026-03-10 17:00", now=NOW,
                          pengulangan="harian")
    f = FormUbahTask(conn, jam=lambda: NOW)
    f.show()
    try:
        assert f.ulangi_combo.currentData() == "harian"
        f.ulangi_combo.setCurrentIndex(3)
        f.tombol_simpan.click()
        assert data.list_tasks(conn)[0]["pengulangan"] == "bulanan"
    finally:
        if shiboken6.isValid(f):
            f.close()


def test_form_ubah_menampilkan_tanda_berulang_di_pilihan(app, conn):
    data.simpan_task_baru(conn, "Kantor", "Backup", "2026-03-10 17:00", now=NOW,
                          pengulangan="harian")
    f = FormUbahTask(conn, jam=lambda: NOW)
    try:
        assert "setiap hari" in f.pilih_combo.itemText(0)
    finally:
        f.close()
