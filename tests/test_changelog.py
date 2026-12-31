"""Penjaga CHANGELOG.md (#84): format Keep a Changelog, satu rilis v0.1.0, dan tautannya."""
import importlib.util
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
CHANGELOG = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
REPO_URL = "https://github.com/samuel-geraldo/ctrl-coco"


def _catatan_rilis():
    path = REPO / "scripts" / "catatan_rilis.py"
    spec = importlib.util.spec_from_file_location("catatan_rilis", path)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def judul_versi():
    """(versi, tanggal atau None) untuk tiap judul `## [...]`, menurut urutan muncul."""
    return re.findall(r"^## \[([^\]]+)\](?: - (\d{4}-\d{2}-\d{2}))?$", CHANGELOG, re.MULTILINE)


def test_satu_rilis_v010_di_bawah_unreleased():
    # Belum ada yang pernah dirilis, jadi semua yang ada di main masuk rilis pertama.
    assert [v for v, _ in judul_versi()] == ["Unreleased", "0.1.0"]


def test_v010_bertanggal_dan_unreleased_tanpa_tanggal():
    tanggal = dict(judul_versi())
    assert tanggal["Unreleased"] == ""
    assert tanggal["0.1.0"]


def test_workflow_rilis_bisa_menyusun_catatan_v010():
    isi = _catatan_rilis().bagian_changelog(CHANGELOG, "v0.1.0")
    assert "### " in isi


@pytest.mark.parametrize(
    "issue",
    [
        "#76",   # jalan otomatis
        "#85",   # studi kasus
        "#150",  # winreg
        "#153",  # cadangan database
        "#154",  # ubah dan hapus task
        "#155",  # notifikasi deadline
        "#159",  # menu ikon tray
        "#161",  # Coco satu anjing di semua pose
        "#163",  # README empat ekspresi
        "#165",  # sprite dari gambar AI
        "#169",  # task berulang
        "#171",  # cari
        "#173",  # kolom ulangi di CSV
        "#175",  # notifikasi semua task
        "#176",  # bulanan kembali ke tanggal asal
        "#177",  # cadangan saat database terkunci
        "#181",  # README ringkas
        "#185",  # Coco jalan-jalan
        "#187",  # ingat posisi dan jalan-jalan
    ],
)
def test_perubahan_yang_sudah_di_main_tercatat_di_v010(issue):
    isi = _catatan_rilis().bagian_changelog(CHANGELOG, "v0.1.0")
    assert re.search(rf"{issue}\b", isi)


def test_sprite_tidak_lagi_disebut_sementara():
    # Sejak #165 gambar Coco dibuat dengan AI; skrip sprite sementara sudah dihapus.
    isi = _catatan_rilis().bagian_changelog(CHANGELOG, "v0.1.0")
    assert "pixel art asli menyusul" not in isi
    assert "Gemini" in isi


def test_tautan_versi_di_bawah():
    assert f"[Unreleased]: {REPO_URL}/compare/v0.1.0...HEAD" in CHANGELOG
    assert f"[0.1.0]: {REPO_URL}/releases/tag/v0.1.0" in CHANGELOG
    assert "[0.2.0]" not in CHANGELOG


def test_tidak_lagi_menyebut_belum_ada_versi_dirilis():
    assert "Belum ada versi yang dirilis" not in CHANGELOG


@pytest.mark.parametrize(
    "gambar", ["docs/gambar/coco_animasi.gif", "docs/gambar/form_ubah_task.png"]
)
def test_rilis_010_menampilkan_gif_dan_form_ubah_task(gambar):
    isi = _catatan_rilis().bagian_changelog(CHANGELOG, "v0.1.0")
    assert f'src="{gambar}"' in isi
