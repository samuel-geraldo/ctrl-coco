"""Penjaga README (#77): susunan bagian, kalimat Privasi, peta jalan, dan gambar yang ada."""
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
README = (REPO / "README.md").read_text(encoding="utf-8")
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


def test_susunan_bagian_mengikuti_issue_77():
    urutan = ["Fitur", "Privasi", "Cara instal", "FAQ", "Cara build dan tes", "Lisensi"]
    judul = judul_bagian()
    posisi = [judul.index(j) for j in urutan]
    assert posisi == sorted(posisi)


def test_peta_jalan_ada_sebelum_lisensi():
    judul = judul_bagian()
    assert judul.index("Peta jalan") < judul.index("Lisensi")


def test_privasi_memuat_kalimat_wajib():
    assert "semua data lokal, tanpa akun dan jaringan" in isi_bagian("Privasi").lower()


def peta_per_versi():
    """Butir peta jalan rilis v0.1.0 sebagai daftar (tanda centang, teks), dan sisanya."""
    v010, sesudah = isi_bagian("Peta jalan").split("**Sesudah v0.1.0**", 1)
    return [re.findall(r"^- \[([ x])\] (.+)$", t, re.MULTILINE) for t in (v010, sesudah)]


def test_peta_jalan_satu_rilis_pertama():
    # Belum ada yang dirilis: semua yang ada di main masuk v0.1.0, tanpa v0.2.0 terpisah.
    peta = isi_bagian("Peta jalan")
    assert "**v0.1.0** (rilis pertama)" in peta
    assert "v0.2.0" not in peta
    assert "(opsional)" not in peta  # penanda lama sebelum milestone ada


@pytest.mark.parametrize(
    "fitur",
    [
        "Tahap 6: jendela Tinjauan mingguan",
        "waktu penyelesaian",
        "SQL view",
        "Batalkan status selesai dan isi log",
        "Kelas dasar form",
        "cakupan tes",
        "Opsi jalan otomatis",
        "Studi kasus portofolio",
        "Cadangan database",
        "Ubah dan hapus task",
        "Notifikasi deadline",
        "Gambar Coco",
        "Task berulang",
        "Cari task dan catatan log",
    ],
)
def test_v010_memuat_fitur_yang_sudah_ada_di_main_dan_tercentang(fitur):
    v010, _ = peta_per_versi()
    assert [centang for centang, teks in v010 if fitur in teks] == ["x"]


def test_v010_menyisakan_dua_butir_rilis():
    v010, _ = peta_per_versi()
    belum = [teks for centang, teks in v010 if centang == " "]
    for teks, kata in zip(belum, ("CHANGELOG", "Release v0.1.0"), strict=True):
        assert kata in teks


def test_readme_bergambar_sudah_dicentang():
    v010, _ = peta_per_versi()
    assert [centang for centang, teks in v010 if "README bergambar" in teks] == ["x"]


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


def test_sesudah_v010_berisi_gambar_coco_tangan():
    # Gambar AI sudah dipakai; gambar buatan tangan tetap rencana (#40, #71 sampai #73).
    _, sesudah = peta_per_versi()
    assert sesudah == [(" ", "Gambar Coco buatan tangan (pixel art)")]


def test_peta_jalan_hanya_berisi_kotak_centang():
    peta = isi_bagian("Peta jalan")
    butir = [b for b in peta.splitlines() if b.startswith("- ")]
    assert butir
    assert all(re.match(r"- \[[ x]\] ", b) for b in butir)


def test_semua_gambar_relatif_ada_filenya():
    # Gambar rusak tampil sebagai ikon patah di halaman repo; tautan ke berkas yang
    # belum ada dicegah di sini.
    markdown = re.findall(r"!\[[^\]]*\]\(([^)\s]+)", README)
    html = re.findall(r'<img[^>]*src="([^"]+)"', README)
    relatif = [s for s in markdown + html if not s.startswith(("http://", "https://"))]
    assert relatif
    for s in relatif:
        assert (REPO / s).is_file(), s


def test_tautan_anchor_internal_menunjuk_ke_judul_yang_ada():
    def slug(judul):
        return re.sub(r"[^\w\- ]", "", judul.lower()).strip().replace(" ", "-")

    judul = {slug(j) for j in re.findall(r"^#{2,3} (.+)$", TANPA_KODE, flags=re.MULTILINE)}
    for anchor in re.findall(r"\]\(#([^)]+)\)", README):
        assert anchor in judul, anchor


def test_ringkasan_data_contoh_sesuai_seed_demo():
    # #148: angka di README sama dengan isi scripts/seed_demo.py.
    assert (
        "4 area dengan 23 task: Kuliah (6 dari 8 selesai), Portofolio (3 dari 6), "
        "Olahraga (5 dari 5), Bahasa Inggris (2 dari 4)"
    ) in README


def test_lokasi_data_menjelaskan_cadangan_dan_cara_memulihkan():
    # #153: pengguna tahu di mana cadangan disimpan dan bagaimana memakainya.
    bagian = README.split("### Lokasi data", 1)[1].split("\n### ", 1)[0]
    assert r"%APPDATA%\CtrlCoco\cadangan" in bagian
    assert "7" in bagian
    assert "memulihkan" in bagian.lower()


def test_struktur_proyek_memuat_cadangan_py():
    assert "cadangan.py" in README


def test_fitur_menjelaskan_ubah_dan_hapus_task():
    # #154: menu baru tercantum di daftar menu dan punya penjelasan sendiri.
    fitur = isi_bagian("Fitur")
    assert "**Ubah task…**" in fitur
    assert "### Mengubah atau menghapus task" in README
    assert "form_ubah_task.py" in README


def test_fitur_menjelaskan_notifikasi_deadline():
    # #155: notifikasi Windows dijelaskan, beserta batas 60 menit dan sekali per task.
    fitur = isi_bagian("Fitur")
    assert "### Notifikasi deadline" in fitur
    assert "60 menit" in fitur
    assert "pengingat.py" in README


def test_notifikasi_menjelaskan_menu_ikon_tray():
    # #159: klik ikon tray dan menunya.
    fitur = isi_bagian("Fitur")
    assert "**Tampilkan Coco**" in fitur


def test_tabel_ekspresi_menamai_dan_menjelaskan_keempat_ekspresi():
    # #163: tiap gambar Coco punya nama dan keterangan kapan ekspresi itu muncul.
    tabel = re.search(r"<table>.*?</table>", isi_bagian("Fitur"), re.DOTALL).group(0)
    assert re.findall(r"widget_(\w+)\.png", tabel) == ["tidur", "senang", "waspada", "lompat"]
    keterangan = re.findall(r"<b>(\w+)</b><br>([^<]+)</td>", tabel)
    assert [nama for nama, _ in keterangan] == ["Tidur", "Senang", "Waspada", "Lompat"]


def test_bagian_gambar_menyebut_widget_lompat():
    bagian = README.split("### Membuat gambar README", 1)[1].split("\n### ", 1)[0]
    assert "`widget_lompat.png`" in bagian
