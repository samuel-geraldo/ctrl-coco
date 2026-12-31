"""Tes pencarian task dan catatan log (#171)."""
from datetime import datetime

import pytest
import shiboken6
from ctrlcoco.jendela_cari import JendelaCari, teks_hasil

from ctrlcoco import data

NOW = datetime(2026, 3, 10, 9, 30)


@pytest.fixture
def isi(conn):
    kuliah = data.add_area(conn, "Kuliah")
    magang = data.add_area(conn, "Magang")
    data.add_task(conn, kuliah, "Laporan praktikum", "2026-03-12 23:59", now=NOW)       # id 1
    selesai = data.add_task(conn, magang, "Rapat mingguan", "2026-03-05 10:00",
                            now=datetime(2026, 3, 1, 8, 0))                            # id 2
    data.complete_task(conn, selesai, now=datetime(2026, 3, 5, 9, 0))
    data.add_task(conn, magang, "Belajar SQL", now=datetime(2026, 3, 8, 8, 0))          # id 3
    data.set_daily_log(conn, "2026-03-09", True, True, "Menulis laporan SQL")
    data.set_daily_log(conn, "2026-03-07", True, False, "Istirahat")
    data.set_daily_log(conn, "2026-03-06", False, False, None)
    return conn


def ringkas(hasil):
    return [(h["jenis"], h["judul"]) for h in hasil]


# --- data.cari ---

def test_cari_judul_task_dan_catatan_log_tanpa_beda_huruf(isi):
    assert ringkas(data.cari(isi, "LAPORAN")) == [
        ("task", "Laporan praktikum"),
        ("log", "Menulis laporan SQL"),
    ]


def test_cari_nama_area_menemukan_semua_task_di_area_itu(isi):
    assert sorted(ringkas(data.cari(isi, "magang"))) == [
        ("task", "Belajar SQL"),
        ("task", "Rapat mingguan"),
    ]


def test_urutan_terbaru_di_atas(isi):
    # Task berdeadline memakai deadline, task tanpa deadline memakai waktu dibuat,
    # log memakai tanggalnya.
    assert ringkas(data.cari(isi, "sql")) == [
        ("log", "Menulis laporan SQL"),     # 2026-03-09
        ("task", "Belajar SQL"),            # dibuat 2026-03-08 08:00
    ]


def test_kolom_hasil_task(isi):
    hasil = data.cari(isi, "rapat")[0]
    assert dict(hasil) == {
        "jenis": "task",
        "waktu": "2026-03-05 10:00",
        "judul": "Rapat mingguan",
        "area": "Magang",
        "status": "done",
        "deadline": "2026-03-05 10:00",
    }


def test_kolom_hasil_log(isi):
    hasil = data.cari(isi, "istirahat")[0]
    assert dict(hasil) == {
        "jenis": "log",
        "waktu": "2026-03-07",
        "judul": "Istirahat",
        "area": None,
        "status": None,
        "deadline": None,
    }


@pytest.mark.parametrize("kata", ["", "   ", None])
def test_kata_kosong_tanpa_hasil(isi, kata):
    assert data.cari(isi, kata) == []


def test_spasi_di_awal_dan_akhir_dibuang(isi):
    assert ringkas(data.cari(isi, "  istirahat \n")) == [("log", "Istirahat")]


def test_persen_dan_garis_bawah_dicari_apa_adanya(conn):
    area = data.add_area(conn, "Kuliah")
    data.add_task(conn, area, "Diskon 50% semua", now=NOW)
    data.add_task(conn, area, "file_lama.txt", now=NOW)
    data.add_task(conn, area, "fileXlama", now=NOW)
    data.add_task(conn, area, "Pakai \\ garis miring", now=NOW)
    assert ringkas(data.cari(conn, "%")) == [("task", "Diskon 50% semua")]
    assert ringkas(data.cari(conn, "file_")) == [("task", "file_lama.txt")]
    assert ringkas(data.cari(conn, "\\")) == [("task", "Pakai \\ garis miring")]


def test_batas_hasil(conn):
    area = data.add_area(conn, "Kuliah")
    for i in range(5):
        data.add_task(conn, area, f"Kuis {i}", now=datetime(2026, 3, 1 + i, 8, 0))
    hasil = data.cari(conn, "kuis", batas=3)
    assert ringkas(hasil) == [("task", "Kuis 4"), ("task", "Kuis 3"), ("task", "Kuis 2")]


def test_log_tanpa_catatan_tidak_ikut(isi):
    assert all(h["judul"] is not None for h in data.cari(isi, "a"))


# --- teks hasil ---

def test_teks_hasil_task_belum_selesai(isi):
    hasil = data.cari(isi, "praktikum")[0]
    assert teks_hasil(hasil) == (
        "Task · Laporan praktikum · Kuliah · belum selesai · deadline 12/03/2026 23:59"
    )


def test_teks_hasil_task_selesai_tanpa_deadline(conn):
    area = data.add_area(conn, "Kuliah")
    t = data.add_task(conn, area, "Baca buku", now=NOW)
    data.complete_task(conn, t, now=NOW)
    assert teks_hasil(data.cari(conn, "buku")[0]) == "Task · Baca buku · Kuliah · selesai"


def test_teks_hasil_log(isi):
    assert teks_hasil(data.cari(isi, "istirahat")[0]) == "Log 07/03/2026 · Istirahat"


# --- jendela ---

@pytest.fixture
def jendela(app, isi):
    j = JendelaCari(isi)
    j.show()
    yield j
    if shiboken6.isValid(j):
        j.close()


def daftar(j):
    return [j.hasil_list.item(i).text() for i in range(j.hasil_list.count())]


def test_jendela_awal_kosong_dengan_petunjuk(jendela):
    assert jendela.windowTitle() == "Cari"
    assert daftar(jendela) == []
    assert jendela.info_label.text() == "Ketik untuk mencari task, area, atau catatan log."


def test_mengetik_langsung_menampilkan_hasil(jendela):
    jendela.kata_edit.setText("laporan")
    assert daftar(jendela) == [
        "Task · Laporan praktikum · Kuliah · belum selesai · deadline 12/03/2026 23:59",
        "Log 09/03/2026 · Menulis laporan SQL",
    ]
    assert jendela.info_label.text() == "2 hasil"


def test_tanpa_hasil_menampilkan_pesan(jendela):
    jendela.kata_edit.setText("tidak ada kata ini")
    assert daftar(jendela) == []
    assert jendela.info_label.text() == "Tidak ada hasil untuk \"tidak ada kata ini\""


def test_mengosongkan_kata_menghapus_hasil(jendela):
    jendela.kata_edit.setText("laporan")
    jendela.kata_edit.setText("")
    assert daftar(jendela) == []
    assert jendela.info_label.text() == "Ketik untuk mencari task, area, atau catatan log."


def test_hasil_terlalu_banyak_diberi_tahu(app, conn):
    area = data.add_area(conn, "Kuliah")
    for i in range(5):
        data.add_task(conn, area, f"Kuis {i}", now=NOW)
    j = JendelaCari(conn, batas=3)
    try:
        j.kata_edit.setText("kuis")
        assert len(daftar(j)) == 3
        assert j.info_label.text() == "3 hasil teratas. Perjelas kata pencarian untuk hasil lain."
    finally:
        j.close()


def test_error_database_tampil_tanpa_crash(app, conn, monkeypatch):
    import sqlite3

    from ctrlcoco import jendela_cari

    def gagal(*a, **k):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(jendela_cari, "cari", gagal)
    j = JendelaCari(conn)
    try:
        j.kata_edit.setText("apa")
        assert daftar(j) == []
        assert "database is locked" in j.info_label.text()
    finally:
        j.close()
