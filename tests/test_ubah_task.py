"""Ubah dan hapus task (#154): fungsi data tanpa Qt."""
from datetime import datetime

import pytest

from ctrlcoco import data

NOW = datetime(2026, 3, 10, 9, 30)


@pytest.fixture
def dua_task(conn):
    kuliah = data.add_area(conn, "Kuliah")
    data.add_area(conn, "Magang")
    data.add_task(conn, kuliah, "Laporan praktikum", "2026-03-12 23:59", now=NOW)  # id 1
    data.add_task(conn, kuliah, "Kuis", "2026-03-11 08:00", now=NOW)               # id 2
    return conn


def baris(conn, task_id):
    return conn.execute(
        "SELECT area.name, task.title, task.deadline, task.status, task.created_at"
        " FROM task JOIN area ON area.id = task.area_id WHERE task.id = ?",
        (task_id,),
    ).fetchone()


def jumlah_area(conn):
    return conn.execute("SELECT COUNT(*) FROM area").fetchone()[0]


# --- ubah_task ---

def test_ubah_judul_area_dan_deadline(dua_task):
    data.ubah_task(dua_task, 1, "Magang", "Laporan magang", "2026-03-15 17:00")
    assert tuple(baris(dua_task, 1)) == (
        "Magang", "Laporan magang", "2026-03-15 17:00", "todo", "2026-03-10 09:30"
    )


def test_ubah_tidak_menyentuh_task_lain(dua_task):
    data.ubah_task(dua_task, 1, "Magang", "Laporan magang", None)
    assert tuple(baris(dua_task, 2))[:3] == ("Kuliah", "Kuis", "2026-03-11 08:00")


def test_ubah_deadline_kosong_berarti_tanpa_deadline(dua_task):
    data.ubah_task(dua_task, 1, "Kuliah", "Laporan praktikum", "   ")
    assert baris(dua_task, 1)["deadline"] is None


def test_ubah_judul_dan_deadline_dibersihkan_dari_spasi(dua_task):
    data.ubah_task(dua_task, 1, " Kuliah ", "  Laporan  ", " 2026-03-13 10:00 ")
    assert tuple(baris(dua_task, 1))[:3] == ("Kuliah", "Laporan", "2026-03-13 10:00")


def test_ubah_area_beda_huruf_memakai_area_lama(dua_task):
    data.ubah_task(dua_task, 1, "magang", "Laporan", None)
    assert baris(dua_task, 1)["name"] == "Magang"
    assert jumlah_area(dua_task) == 2


def test_ubah_ke_area_baru_membuat_area(dua_task):
    data.ubah_task(dua_task, 1, "Organisasi", "Laporan", None)
    assert baris(dua_task, 1)["name"] == "Organisasi"
    assert jumlah_area(dua_task) == 3


@pytest.mark.parametrize(
    "area, judul, deadline, pesan",
    [
        ("Kuliah", "   ", None, "Judul task wajib diisi"),
        ("  ", "Laporan", None, "Nama area wajib diisi"),
        ("Kuliah", "Laporan", "12-03-2026 10:00", "deadline"),
    ],
)
def test_ubah_isian_salah_ditolak_dan_task_tidak_berubah(dua_task, area, judul, deadline, pesan):
    sebelum = tuple(baris(dua_task, 1))
    with pytest.raises(ValueError, match=pesan):
        data.ubah_task(dua_task, 1, area, judul, deadline)
    assert tuple(baris(dua_task, 1)) == sebelum


def test_ubah_task_tidak_ada_ditolak_dan_area_baru_dibatalkan(dua_task):
    with pytest.raises(ValueError, match="Task tidak ditemukan: 99"):
        data.ubah_task(dua_task, 99, "Organisasi", "Apa saja", None)
    assert jumlah_area(dua_task) == 2


def test_ubah_task_yang_sudah_selesai_ditolak(dua_task):
    data.complete_task(dua_task, 1, now=NOW)
    with pytest.raises(ValueError, match="sudah selesai"):
        data.ubah_task(dua_task, 1, "Kuliah", "Judul baru", None)
    assert baris(dua_task, 1)["title"] == "Laporan praktikum"


def test_ubah_dengan_judul_berisi_tanda_kutip_aman(dua_task):
    data.ubah_task(dua_task, 1, "Kuliah", "Laporan'); DROP TABLE task; --", None)
    assert baris(dua_task, 1)["title"] == "Laporan'); DROP TABLE task; --"
    assert baris(dua_task, 2) is not None


# --- hapus_task ---

def test_hapus_task_menghapus_satu_baris(dua_task):
    data.hapus_task(dua_task, 1)
    assert baris(dua_task, 1) is None
    assert baris(dua_task, 2) is not None


def test_hapus_task_tidak_menghapus_area(dua_task):
    data.hapus_task(dua_task, 1)
    data.hapus_task(dua_task, 2)
    assert jumlah_area(dua_task) == 2


def test_hapus_task_tidak_ada_ditolak(dua_task):
    with pytest.raises(ValueError, match="Task tidak ditemukan: 99"):
        data.hapus_task(dua_task, 99)


def test_hapus_task_yang_sudah_selesai_ditolak(dua_task):
    # Task selesai adalah riwayat untuk Ringkasan dan Tinjauan: tidak dihapus dari sini.
    data.complete_task(dua_task, 1, now=NOW)
    with pytest.raises(ValueError, match="sudah selesai"):
        data.hapus_task(dua_task, 1)
    assert baris(dua_task, 1) is not None
