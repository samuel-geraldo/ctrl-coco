"""Cadangan database otomatis harian (#153)."""
import sqlite3
from datetime import date

import pytest

from ctrlcoco import cadangan, data, db

HARI_INI = date(2026, 12, 16)


@pytest.fixture
def db_berisi(tmp_path):
    """Database di file dengan satu area dan satu task."""
    conn = db.connect(tmp_path / "ctrlcoco.db")
    db.init_db(conn)
    area = data.add_area(conn, "Kuliah")
    data.add_task(conn, area, "Laporan praktikum", "2026-12-20 09:00")
    yield conn
    conn.close()


def judul_task(path):
    c = sqlite3.connect(path)
    try:
        return [r[0] for r in c.execute("SELECT title FROM task")]
    finally:
        c.close()


def test_nama_file_cadangan_memakai_tanggal():
    assert cadangan.nama_file(HARI_INI) == "ctrlcoco-2026-12-16.db"


def test_cadangan_berisi_data_yang_sama(db_berisi, tmp_path):
    hasil = cadangan.buat_cadangan(db_berisi, tmp_path / "cadangan", HARI_INI)
    assert hasil == tmp_path / "cadangan" / "ctrlcoco-2026-12-16.db"
    assert judul_task(hasil) == ["Laporan praktikum"]


def test_folder_cadangan_dibuat_bila_belum_ada(db_berisi, tmp_path):
    folder = tmp_path / "a" / "b"
    cadangan.buat_cadangan(db_berisi, folder, HARI_INI)
    assert folder.is_dir()


def test_satu_cadangan_per_hari(db_berisi, tmp_path):
    folder = tmp_path / "cadangan"
    pertama = cadangan.buat_cadangan(db_berisi, folder, HARI_INI)
    data.add_task(db_berisi, 1, "Task baru", "2026-12-21 09:00")
    # Dibuka lagi di hari yang sama: cadangan pagi tadi tidak ditimpa.
    assert cadangan.buat_cadangan(db_berisi, folder, HARI_INI) is None
    assert judul_task(pertama) == ["Laporan praktikum"]


def test_hanya_tujuh_cadangan_terbaru_disimpan(db_berisi, tmp_path):
    folder = tmp_path / "cadangan"
    for hari in range(1, 11):
        cadangan.buat_cadangan(db_berisi, folder, date(2026, 12, hari))
    tersisa = sorted(p.name for p in folder.iterdir())
    assert tersisa == [f"ctrlcoco-2026-12-{h:02d}.db" for h in range(4, 11)]


def test_jumlah_simpan_bisa_diatur(db_berisi, tmp_path):
    folder = tmp_path / "cadangan"
    for hari in range(1, 5):
        cadangan.buat_cadangan(db_berisi, folder, date(2026, 12, hari), simpan=2)
    assert sorted(p.name for p in folder.iterdir()) == [
        "ctrlcoco-2026-12-03.db", "ctrlcoco-2026-12-04.db",
    ]


def test_file_lain_di_folder_tidak_disentuh(db_berisi, tmp_path):
    folder = tmp_path / "cadangan"
    folder.mkdir()
    lain = [folder / "catatan.txt", folder / "ctrlcoco-salinan-manual.db",
            folder / "ctrlcoco-2026-13-40.db"]
    for p in lain:
        p.write_text("jangan dihapus")
    for hari in range(1, 11):
        cadangan.buat_cadangan(db_berisi, folder, date(2026, 12, hari), simpan=1)
    assert all(p.exists() for p in lain)


def test_simpan_kurang_dari_satu_ditolak(db_berisi, tmp_path):
    with pytest.raises(ValueError):
        cadangan.buat_cadangan(db_berisi, tmp_path, HARI_INI, simpan=0)


def test_folder_cadangan_di_sebelah_database(tmp_path):
    assert cadangan.folder_untuk(tmp_path / "ctrlcoco.db") == tmp_path / "cadangan"
