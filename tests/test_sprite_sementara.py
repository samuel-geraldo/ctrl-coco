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
# Warna ciri Coco di palet docs/sprite.md.
WARNA_TELINGA = "#8a5a20"
WARNA_KEPALA = "#e3a448"
WARNA_UJUNG_EKOR = "#f3dcaa"
# Tingkat warna dari gelap ke terang.
GRADASI_BULU = ("#b97d2e", "#c58834", "#d1923a", "#da9b41", "#e3a448", "#ebb35a", "#f4c26c")
GRADASI_TELINGA = ("#76491a", "#8a5a20", "#996525", "#a8702a")
WARNA_LIONTIN = "#ffb703"
WARNA_PIPI = "#e8876a"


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


# --- anjing yang sama di semua pose (#161) ---

def piksel_warna(gambar, warna):
    """Titik (x, y) yang berwarna tepat `warna`."""
    return {
        (x, y)
        for x in range(gambar.width())
        for y in range(gambar.height())
        if gambar.pixelColor(x, y).alpha() and gambar.pixelColor(x, y).name() == warna
    }


def bentuk(titik):
    """Titik digeser ke pojok kiri atas, jadi yang dibandingkan bentuknya, bukan letaknya."""
    kiri = min(x for x, _ in titik)
    atas = min(y for _, y in titik)
    return {(x - kiri, y - atas) for x, y in titik}


@pytest.mark.parametrize("kondisi", SEMUA)
def test_telinga_sama_dengan_pose_tidur(app, kondisi):
    acuan = bentuk(piksel_warna(QImage(str(berkas_frame("tidur")[0])), WARNA_TELINGA))
    for path in berkas_frame(kondisi):
        telinga = piksel_warna(QImage(str(path)), WARNA_TELINGA)
        assert telinga and bentuk(telinga) == acuan, path.name


@pytest.mark.parametrize("kondisi", SEMUA)
def test_telinga_menggantung_di_bawah_puncak_kepala(app, kondisi):
    for path in berkas_frame(kondisi):
        gambar = QImage(str(path))
        puncak_telinga = min(y for _, y in piksel_warna(gambar, WARNA_TELINGA))
        puncak_kepala = min(y for _, y in piksel_warna(gambar, WARNA_KEPALA))
        assert puncak_telinga > puncak_kepala, path.name


@pytest.mark.parametrize("kondisi", SEMUA)
def test_ujung_ekor_krem_di_semua_pose(app, kondisi):
    for path in berkas_frame(kondisi):
        krem = piksel_warna(QImage(str(path)), WARNA_UJUNG_EKOR)
        # Dada juga krem, tetapi letaknya di tengah; ekor selalu di sisi kanan.
        assert any(x >= 48 for x, _ in krem), path.name


@pytest.mark.parametrize("kondisi", SEMUA)
def test_pipi_merona_di_kedua_sisi(app, kondisi):
    for path in berkas_frame(kondisi):
        gambar = QImage(str(path))
        kepala = [x for x, _ in piksel_warna(gambar, WARNA_KEPALA)]
        pipi = {x for x, _ in piksel_warna(gambar, WARNA_PIPI)}
        assert pipi, path.name
        assert min(kepala) < min(pipi) < max(pipi) < max(kepala), path.name
        assert max(pipi) - min(pipi) > 15, path.name  # dua pipi, bukan satu


@pytest.mark.parametrize("kondisi", SEMUA)
def test_semua_warna_ada_di_palet_panduan(app, kondisi):
    panduan = (REPO / "docs" / "sprite.md").read_text(encoding="utf-8")
    palet = set(re.findall(r"^\|[^|]+\| `(#[0-9a-f]{6})` \|", panduan, re.MULTILINE))
    for path in berkas_frame(kondisi):
        gambar = QImage(str(path))
        warna = {
            gambar.pixelColor(x, y).name()
            for x in range(64)
            for y in range(64)
            if gambar.pixelColor(x, y).alpha()
        }
        assert warna <= palet, path.name


def kepala_tanpa_ekspresi(gambar):
    """{(x, y): warna} kepala dan telinga, dihitung dari warna dasar telinga kiri.

    Daerah mata, alis, dan mulut dilewati karena memang berubah menurut suasana hati. Bagian
    di bawah telinga juga dilewati karena bisa tertutup kaki atau kalung.
    """
    telinga = piksel_warna(gambar, WARNA_TELINGA)
    kiri = min(x for x, _ in telinga)
    atas = min(y for _, y in telinga)
    hasil = {}
    for x in range(-2, 47):
        for y in range(-13, 13):
            mata = 11 <= x <= 34 and -8 <= y <= 5
            mulut = 17 <= x <= 27 and y >= 10
            warna = gambar.pixelColor(kiri + x, atas + y)
            if not mata and not mulut and warna.alpha():
                hasil[(x, y)] = warna.name()
    return hasil


@pytest.mark.parametrize("kondisi", SEMUA)
def test_kepala_sama_persis_di_semua_frame(app, kondisi):
    acuan = kepala_tanpa_ekspresi(QImage(str(berkas_frame("senang")[0])))
    for path in berkas_frame(kondisi):
        kepala = kepala_tanpa_ekspresi(QImage(str(path)))
        # Di luar kepala boleh ada badan, gelembung, atau kilau.
        beda = {titik for titik, warna in acuan.items() if kepala.get(titik) != warna}
        assert not beda, path.name


@pytest.mark.parametrize("kondisi", SEMUA)
def test_liontin_kalung_terlihat_di_semua_frame(app, kondisi):
    for path in berkas_frame(kondisi):
        # Oranye hanya dipakai bayangan liontin; kilau lompat memakai kuning.
        assert piksel_warna(QImage(str(path)), WARNA_LIONTIN), path.name


@pytest.mark.parametrize("kondisi", SEMUA)
def test_kaki_di_garis_lantai_yang_sama(app, kondisi):
    for path in berkas_frame(kondisi):
        gambar = QImage(str(path))
        dasar = max(
            y for x in range(64) for y in range(64) if gambar.pixelColor(x, y).alpha()
        )
        assert dasar == (63 if path.name in ("lompat_2.png", "lompat_3.png") else 62), path.name


@pytest.mark.parametrize("kondisi", SEMUA)
def test_bulu_bergradasi_halus(app, kondisi):
    for path in berkas_frame(kondisi):
        gambar = QImage(str(path))
        # Minimal 20 piksel per warna, supaya setiap tingkat benar-benar terlihat.
        for tingkat in (GRADASI_BULU, GRADASI_TELINGA):
            for warna in tingkat:
                assert len(piksel_warna(gambar, warna)) >= 20, (path.name, warna)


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
