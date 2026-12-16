"""Penjaga sprite sementara Coco (#71-#73, lompat #146), buatan tools/buat_sprite_sementara.py.

Header PNG dibaca langsung dan gambarnya lewat QImage, jadi tes tidak butuh Pillow.
"""
import re
import struct
from datetime import datetime
from pathlib import Path

import pytest
from PySide6.QtGui import QImage

from ctrlcoco import data
from ctrlcoco.aset import folder_sprite
from ctrlcoco.mood import MOODS
from ctrlcoco.sprites import SPRITE_WIDTH, load_frames, placeholder_frames
from ctrlcoco.widget import CocoWidget

REPO = Path(__file__).resolve().parents[1]
SKRIP = "tools/buat_sprite_sementara.py"
NOW = datetime(2026, 3, 10, 9, 30)
JENIS_RGBA = 6  # kolom "color type" di header PNG: truecolor dengan alfa
# Tiga kondisi Coco ditambah lompat untuk perayaan (#146).
SEMUA = (*MOODS, "lompat")


def berkas_frame(kondisi):
    """PNG sebuah kondisi, urut menurut nomor frame."""
    return sorted(
        folder_sprite().glob(f"{kondisi}_*.png"), key=lambda p: int(p.stem.rsplit("_", 1)[1])
    )


def header_png(path):
    """(lebar, tinggi, bit per kanal, jenis warna) dari chunk IHDR."""
    awal = path.read_bytes()[:26]
    assert awal[:8] == b"\x89PNG\r\n\x1a\n"
    assert awal[12:16] == b"IHDR"
    return struct.unpack(">IIBB", awal[16:26])


def tampilan(kondisi):
    """Frame pertama kondisi seperti dimuat widget, dipastikan bukan gambar sementara."""
    gambar = load_frames(kondisi)[0].toImage()
    assert gambar not in [f.toImage() for f in placeholder_frames(kondisi)]
    return gambar


def siapkan_waspada(conn):
    area_id = data.add_area(conn, "Kuliah")
    data.add_task(conn, area_id, "Laporan", deadline="2026-03-10 18:00", now=NOW)


def siapkan_senang(conn):
    data.set_daily_log(conn, "2026-03-10", True, True)


# --- berkas ---

def test_skrip_pembuat_ada_dan_pillow_hanya_dependensi_alat():
    assert (REPO / SKRIP).is_file()
    assert "pillow==" in (REPO / "requirements-tools.txt").read_text(encoding="utf-8").lower()
    assert "pillow" not in (REPO / "requirements.txt").read_text(encoding="utf-8").lower()


@pytest.mark.parametrize("kondisi", SEMUA)
def test_ada_2_sampai_4_frame_bernomor_urut(kondisi):
    nama = [p.name for p in berkas_frame(kondisi)]
    assert 2 <= len(nama) <= 4
    assert nama == [f"{kondisi}_{n}.png" for n in range(1, len(nama) + 1)]


@pytest.mark.parametrize("kondisi", SEMUA)
def test_setiap_frame_64x64_rgba(kondisi):
    berkas = berkas_frame(kondisi)
    assert berkas
    for path in berkas:
        assert header_png(path) == (64, 64, 8, JENIS_RGBA), path.name


@pytest.mark.parametrize("kondisi", SEMUA)
def test_setiap_frame_punya_latar_transparan_dan_tepi_tajam(app, kondisi):
    berkas = berkas_frame(kondisi)
    assert berkas
    for path in berkas:
        gambar = QImage(str(path))
        alfa = {gambar.pixelColor(x, y).alpha() for x in range(64) for y in range(64)}
        # Pixel art: sebuah piksel kosong atau penuh, tanpa setengah tembus pandang.
        assert alfa == {0, 255}, path.name


@pytest.mark.parametrize("kondisi", SEMUA)
def test_frame_tidak_semuanya_sama(app, kondisi):
    gambar = [QImage(str(p)) for p in berkas_frame(kondisi)]
    assert any(g != gambar[0] for g in gambar[1:])


# --- dimuat widget ---

@pytest.mark.parametrize("kondisi", SEMUA)
def test_load_frames_memuat_semua_berkas(app, kondisi):
    frames = load_frames(kondisi)
    assert len(frames) == len(berkas_frame(kondisi))
    sementara = [f.toImage() for f in placeholder_frames(kondisi)]
    assert all(f.toImage() not in sementara for f in frames)
    assert all(f.width() == SPRITE_WIDTH for f in frames)


@pytest.mark.parametrize(
    "kondisi, siapkan",
    [("waspada", siapkan_waspada), ("senang", siapkan_senang), ("tidur", lambda conn: None)],
)
def test_widget_menampilkan_sprite_sesuai_kondisi(app, conn, kondisi, siapkan):
    siapkan(conn)
    w = CocoWidget(conn)
    w.refresh(NOW)
    assert w.mood == kondisi
    assert w.image_label.pixmap().toImage() == tampilan(kondisi)


def test_sprite_waspada_menang_atas_senang(app, conn):
    siapkan_senang(conn)
    siapkan_waspada(conn)
    w = CocoWidget(conn)
    w.refresh(NOW)
    assert w.image_label.pixmap().toImage() == tampilan("waspada")
    assert tampilan("waspada") != tampilan("senang")


def test_perayaan_menampilkan_sprite_lompat(app, conn):
    w = CocoWidget(conn)
    w.refresh(NOW)
    w.mulai_perayaan("Hore!", 1000)
    assert w.image_label.pixmap().toImage() == tampilan("lompat")
    w.next_frame()
    assert w.image_label.pixmap().toImage() == load_frames("lompat")[1].toImage()


def test_lompat_berbeda_dari_ketiga_kondisi(app):
    assert all(tampilan("lompat") != tampilan(kondisi) for kondisi in MOODS)


def test_ketiga_kondisi_tampil_berbeda(app):
    gambar = [tampilan(kondisi) for kondisi in MOODS]
    assert all(a != b for i, a in enumerate(gambar) for b in gambar[i + 1 :])


# --- dokumen ---

@pytest.mark.parametrize("kondisi", SEMUA)
def test_jumlah_frame_sama_dengan_tabel_panduan(kondisi):
    panduan = (REPO / "docs" / "sprite.md").read_text(encoding="utf-8")
    baris = re.search(rf"^\| `{kondisi}` \| (\d+) \|", panduan, re.MULTILINE)
    assert baris, f"baris {kondisi} tidak ada di tabel jumlah frame"
    assert int(baris.group(1)) == len(berkas_frame(kondisi))


def test_readme_menyebut_sprite_sementara_buatan_skrip():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    bagian = re.search(r"^### Sprite$(.*?)(?=^##)", readme, re.MULTILINE | re.DOTALL).group(1)
    assert "sementara" in bagian
    assert SKRIP in bagian
    assert "assets/LICENSE-ASSETS.md" in bagian
    assert "lingkaran berwarna per kondisi" not in readme
    assert "Kenapa Coco masih berupa lingkaran berwarna" not in readme


def test_readme_tidak_lagi_menyebut_lingkaran_hijau():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert "lingkaran hijau" not in readme
