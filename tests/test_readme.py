"""Penjaga README yang ringkas (#77, #181) serta panduan dan catatan pengembangan di docs/."""
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
README = (REPO / "README.md").read_text(encoding="utf-8")
PANDUAN = REPO / "docs" / "panduan.md"
PENGEMBANGAN = REPO / "docs" / "pengembangan.md"
# Isi blok kode dibuang: baris "## ..." di dalamnya (komentar skrip) bukan judul.
TANPA_KODE = re.sub(r"```.*?```", "", README, flags=re.DOTALL)


def judul_bagian():
    """Judul tingkat dua (`## ...`) menurut urutan muncul."""
    return re.findall(r"^## (.+)$", TANPA_KODE, flags=re.MULTILINE)


def isi_bagian(judul):
    pola = rf"^## {re.escape(judul)}$(.*?)(?=^## |\Z)"
    cocok = re.search(pola, TANPA_KODE, re.MULTILINE | re.DOTALL)
    assert cocok, f"bagian {judul!r} tidak ada"
    return cocok.group(1)


def bagian_dokumen(berkas, judul):
    """Isi satu bagian `## judul` dari dokumen di docs/."""
    teks = berkas.read_text(encoding="utf-8")
    assert f"\n## {judul}\n" in teks, f"bagian {judul!r} tidak ada di {berkas.name}"
    return teks.split(f"\n## {judul}\n", 1)[1].split("\n## ", 1)[0]


def test_readme_hanya_berisi_bagian_penting():
    # #181: rincian tiap menu dan urusan pengembang ada di docs/, bukan di README.
    assert judul_bagian() == [
        "Fitur",
        "Sisi teknis",
        "Privasi",
        "Cara instal",
        "Dokumentasi",
        "Status",
        "Lisensi",
        "Penulis",
    ]
    assert len(README.splitlines()) <= 150


@pytest.mark.parametrize("dokumen", ["docs/panduan.md", "docs/pengembangan.md", "CHANGELOG.md"])
def test_readme_menautkan_dokumen_rincian(dokumen):
    assert f"]({dokumen})" in README
    assert (REPO / dokumen).is_file()


@pytest.mark.parametrize("hal", ["PySide6", "SQLite", "user_version", "v_task_selesai", "pytest"])
def test_sisi_teknis_menyebut_bagian_utama_program(hal):
    # #183: pembaca portofolio melihat cara program dibangun langsung dari README.
    assert hal in isi_bagian("Sisi teknis")


def test_privasi_memuat_kalimat_wajib():
    assert "semua data lokal, tanpa akun dan jaringan" in isi_bagian("Privasi").lower()


GAMBAR_FITUR = (
    "docs/gambar/widget_senang.png",
    "docs/gambar/widget_waspada.png",
    "docs/gambar/widget_tidur.png",
    "docs/gambar/widget_lompat.png",
    "docs/gambar/ringkasan.png",
)


@pytest.mark.parametrize("gambar", GAMBAR_FITUR)
def test_fitur_menampilkan_gambar_dari_skrip_tangkapan_layar(gambar):
    # #77: gambar widget (empat ekspresi Coco) dan Ringkasan tampil di bagian Fitur.
    assert f'src="{gambar}"' in isi_bagian("Fitur")
    assert (REPO / gambar).is_file()


def test_semua_gambar_fitur_punya_teks_alternatif():
    fitur = isi_bagian("Fitur")
    for gambar in GAMBAR_FITUR:
        cocok = re.search(rf'<img src="{re.escape(gambar)}" alt="([^"]+)"', fitur)
        assert cocok, gambar


def test_readme_tidak_lagi_menyebut_tangkapan_layar_menyusul():
    assert "begitu pula tangkapan layar" not in README


def test_semua_gambar_relatif_ada_filenya():
    # Gambar rusak tampil sebagai ikon patah di halaman repo; tautan ke berkas yang
    # belum ada dicegah di sini.
    markdown = re.findall(r"!\[[^\]]*\]\(([^)\s]+)", README)
    html = re.findall(r'<img[^>]*src="([^"]+)"', README)
    relatif = [s for s in markdown + html if not s.startswith(("http://", "https://"))]
    assert relatif
    for s in relatif:
        assert (REPO / s).is_file(), s


def slug(judul):
    return re.sub(r"[^\w\- ]", "", judul.lower()).strip().replace(" ", "-")


@pytest.mark.parametrize("dokumen", ["README.md", "docs/panduan.md", "docs/pengembangan.md"])
def test_tautan_dan_gambar_relatif_menunjuk_ke_tujuan_yang_ada(dokumen):
    # Tautan antardokumen ikut diperiksa, termasuk judul yang dituju (#bagian).
    berkas = REPO / dokumen
    teks = berkas.read_text(encoding="utf-8")
    tautan = re.findall(r"\]\(([^)\s]+)\)", teks) + re.findall(r'(?:src|href)="([^"]+)"', teks)
    for t in tautan:
        if t.startswith(("http://", "https://")):
            continue
        jalur, _, anchor = t.partition("#")
        tujuan = (berkas.parent / jalur).resolve() if jalur else berkas
        assert tujuan.exists(), t
        if anchor:
            isi = re.sub(r"```.*?```", "", tujuan.read_text(encoding="utf-8"), flags=re.DOTALL)
            assert anchor in {slug(j) for j in re.findall(r"^#{2,3} (.+)$", isi, re.MULTILINE)}, t


def test_ringkasan_data_contoh_sesuai_seed_demo():
    # #148: angka di panduan sama dengan isi scripts/seed_demo.py.
    assert (
        "4 area dengan 23 task: Kuliah (6 dari 8 selesai), Portofolio (3 dari 6), "
        "Olahraga (5 dari 5), Bahasa Inggris (2 dari 4)"
    ) in bagian_dokumen(PANDUAN, "Mencoba dengan data contoh")


def test_lokasi_data_menjelaskan_cadangan_dan_cara_memulihkan():
    # #153: pengguna tahu di mana cadangan disimpan dan bagaimana memakainya.
    bagian = bagian_dokumen(PANDUAN, "Lokasi data")
    assert r"%APPDATA%\CtrlCoco\cadangan" in bagian
    assert "7" in bagian
    assert "memulihkan" in bagian.lower()


def test_struktur_proyek_memuat_cadangan_py():
    assert "cadangan.py" in bagian_dokumen(PENGEMBANGAN, "Struktur proyek")


def test_panduan_menjelaskan_ubah_dan_hapus_task():
    # #154: menu baru tercantum di daftar menu dan punya penjelasan sendiri.
    assert "**Ubah task…**" in bagian_dokumen(PANDUAN, "Menu klik kanan")
    assert "**Hapus task**" in bagian_dokumen(PANDUAN, "Mengubah atau menghapus task")
    assert "form_ubah_task.py" in bagian_dokumen(PENGEMBANGAN, "Struktur proyek")


def test_panduan_menjelaskan_notifikasi_deadline():
    # #155: notifikasi Windows dijelaskan, beserta batas 60 menit dan sekali per task.
    assert "60 menit" in bagian_dokumen(PANDUAN, "Notifikasi deadline")
    assert "pengingat.py" in bagian_dokumen(PENGEMBANGAN, "Struktur proyek")


def test_notifikasi_menjelaskan_menu_ikon_tray():
    # #159: klik ikon tray dan menunya.
    assert "**Tampilkan Coco**" in bagian_dokumen(PANDUAN, "Notifikasi deadline")


def test_tabel_ekspresi_menamai_dan_menjelaskan_keempat_ekspresi():
    # #163: tiap gambar Coco punya nama dan keterangan kapan ekspresi itu muncul.
    tabel = re.search(r"<table>.*?</table>", isi_bagian("Fitur"), re.DOTALL).group(0)
    assert re.findall(r"widget_(\w+)\.png", tabel) == ["tidur", "senang", "waspada", "lompat"]
    keterangan = re.findall(r"<b>(\w+)</b><br>([^<]+)</td>", tabel)
    assert [nama for nama, _ in keterangan] == ["Tidur", "Senang", "Waspada", "Lompat"]


def test_bagian_gambar_menyebut_widget_lompat():
    bagian = bagian_dokumen(PENGEMBANGAN, "Membuat gambar README")
    assert "`widget_lompat.png`" in bagian
