"""Penjaga sprite Coco dari gambar AI (#165), dipotong oleh tools/potong_sprite.py.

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
SKRIP = "tools/potong_sprite.py"
SUMBER = "tools/sumber/coco_gemini.png"
NOW = datetime(2026, 3, 10, 9, 30)
JENIS_RGBA = 6  # kolom "color type" di header PNG: truecolor dengan alfa
# Tiga kondisi Coco ditambah lompat untuk perayaan (#146).
SEMUA = (*MOODS, "lompat")
# Warna ciri Coco di palet docs/sprite.md.
WARNA_GARIS = "#6a2620"
WARNA_KALUNG = "#cf4038"
WARNA_LIONTIN = "#f0b62e"
WARNA_LIDAH = "#f09a8c"
LANTAI = 62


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

def test_skrip_dan_gambar_sumber_ada():
    assert (REPO / SKRIP).is_file()
    assert (REPO / SUMBER).is_file()
    # Skrip lama akan menimpa gambar baru bila masih ada dan dijalankan.
    assert not (REPO / "tools" / "buat_sprite_sementara.py").exists()


def test_pillow_hanya_dependensi_alat():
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


# --- hasil potongan bersih dan seragam (#165) ---

def isi(gambar):
    """{(x, y): QColor} semua piksel yang tidak kosong."""
    return {
        (x, y): gambar.pixelColor(x, y)
        for x in range(gambar.width())
        for y in range(gambar.height())
        if gambar.pixelColor(x, y).alpha()
    }


def titik_warna(gambar, warna):
    return {titik for titik, w in isi(gambar).items() if w.name() == warna}


@pytest.mark.parametrize("kondisi", SEMUA)
def test_tidak_ada_sisa_latar_magenta(app, kondisi):
    for path in berkas_frame(kondisi):
        for titik, w in isi(QImage(str(path))).items():
            # Ungu berarti merah dan biru sama-sama lebih kuat daripada hijau.
            assert min(w.red(), w.blue()) - w.green() <= 0, (path.name, titik, w.name())


@pytest.mark.parametrize("kondisi", SEMUA)
def test_garis_luar_gelap_dan_utuh(app, kondisi):
    for path in berkas_frame(kondisi):
        piksel = isi(QImage(str(path)))
        for (x, y), w in piksel.items():
            tetangga = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if any(t not in piksel for t in tetangga):
                assert w.name() == WARNA_GARIS, (path.name, x, y)


@pytest.mark.parametrize("kondisi", SEMUA)
def test_semua_warna_ada_di_palet_panduan(app, kondisi):
    panduan = (REPO / "docs" / "sprite.md").read_text(encoding="utf-8")
    palet = set(re.findall(r"^\|[^|]+\| `(#[0-9a-f]{6})` \|", panduan, re.MULTILINE))
    for path in berkas_frame(kondisi):
        assert {w.name() for w in isi(QImage(str(path))).values()} <= palet, path.name


@pytest.mark.parametrize("kondisi", SEMUA)
def test_kaki_di_garis_lantai_yang_sama(app, kondisi):
    for path in berkas_frame(kondisi):
        dasar = max(y for _, y in isi(QImage(str(path))))
        # Hanya puncak lompatan yang terangkat dari lantai.
        assert dasar == (LANTAI - 2 if path.name == "lompat_2.png" else LANTAI), path.name


def test_ukuran_kepala_seragam_di_pose_duduk(app):
    # Kepala menghadap depan dengan pose telinga yang sama; lebarnya boleh beda 1 piksel
    # karena gambar aslinya juga begitu.
    lebar = []
    for kondisi in ("senang", "waspada"):
        atas = [x for x, y in isi(QImage(str(berkas_frame(kondisi)[0]))) if y < 30]
        lebar.append(max(atas) - min(atas) + 1)
    assert abs(lebar[0] - lebar[1]) <= 1


@pytest.mark.parametrize("kondisi", ["senang", "waspada", "lompat"])
def test_kalung_dan_liontin_terlihat(app, kondisi):
    for path in berkas_frame(kondisi):
        gambar = QImage(str(path))
        assert titik_warna(gambar, WARNA_KALUNG), path.name
        assert titik_warna(gambar, WARNA_LIONTIN), path.name


def test_lidah_hanya_saat_senang_dan_lompat(app):
    for kondisi in SEMUA:
        for path in berkas_frame(kondisi):
            ada = bool(titik_warna(QImage(str(path)), WARNA_LIDAH))
            assert ada == (kondisi in ("senang", "lompat")), path.name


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


def test_readme_menyebut_asal_gambar_dengan_jujur():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    panduan = (REPO / "docs" / "pengembangan.md").read_text(encoding="utf-8")
    bagian = re.search(r"^## Sprite$(.*?)(?=^## )", panduan, re.MULTILINE | re.DOTALL).group(1)
    for teks in ("dibuat dengan AI", "Gemini", "bukan digambar tangan"):
        assert teks in readme
        assert teks in bagian
    assert SKRIP in bagian
    assert "assets/LICENSE-ASSETS.md" in bagian
    assert "buat_sprite_sementara" not in readme


@pytest.mark.parametrize("dokumen", ["assets/LICENSE-ASSETS.md", "docs/sprite.md"])
def test_dokumen_aset_menyebut_gambar_ai(dokumen):
    isi_dokumen = (REPO / dokumen).read_text(encoding="utf-8")
    assert "Gemini" in isi_dokumen
    assert "bukan digambar tangan" in isi_dokumen


def test_readme_tidak_lagi_menyebut_lingkaran():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert "lingkaran hijau" not in readme
    assert "lingkaran berwarna per kondisi" not in readme
