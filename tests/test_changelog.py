"""Penjaga CHANGELOG.md (#84): format Keep a Changelog, dua versi, dan tautan antarversi."""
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


def test_urutan_unreleased_lalu_versi_terbaru_dulu():
    assert [v for v, _ in judul_versi()] == ["Unreleased", "0.2.0", "0.1.0"]


def test_tiap_versi_bertanggal_dan_unreleased_tanpa_tanggal():
    tanggal = dict(judul_versi())
    assert tanggal["Unreleased"] == ""
    assert tanggal["0.1.0"] and tanggal["0.2.0"]
    # Keputusan 16 Des 2026: kedua rilis di hari yang sama.
    assert tanggal["0.1.0"] == tanggal["0.2.0"]


@pytest.mark.parametrize("tag", ["v0.1.0", "v0.2.0"])
def test_workflow_rilis_bisa_menyusun_catatan_tiap_versi(tag):
    isi = _catatan_rilis().bagian_changelog(CHANGELOG, tag)
    assert "### " in isi


def test_isi_v020_jalan_otomatis_studi_kasus_dan_perbaikan_winreg():
    isi = _catatan_rilis().bagian_changelog(CHANGELOG, "v0.2.0")
    butir = re.findall(r"^- (.+)$", isi, re.MULTILINE)
    assert len(butir) == 3
    assert "jalan otomatis" in butir[0].lower()
    assert "studi kasus" in butir[1].lower()
    # Perbaikan #150 menyangkut kode jalan otomatis (#76), jadi masuk 0.2.0.
    assert "#150" in butir[2] and "### Fixed" in isi


def test_isi_v020_tidak_terulang_di_v010():
    v010 = _catatan_rilis().bagian_changelog(CHANGELOG, "v0.1.0")
    assert "#76" not in v010
    assert "#85" not in v010


def test_tautan_perbandingan_antarversi_di_bawah():
    assert f"[Unreleased]: {REPO_URL}/compare/v0.2.0...HEAD" in CHANGELOG
    assert f"[0.2.0]: {REPO_URL}/compare/v0.1.0...v0.2.0" in CHANGELOG
    assert f"[0.1.0]: {REPO_URL}/releases/tag/v0.1.0" in CHANGELOG


def test_tidak_lagi_menyebut_belum_ada_versi_dirilis():
    assert "Belum ada versi yang dirilis" not in CHANGELOG
