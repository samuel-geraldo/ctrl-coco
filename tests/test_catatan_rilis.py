"""Tes rilis otomatis (#78): catatan rilis dari CHANGELOG dan workflow draft Release."""
import importlib.util
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
WORKFLOW_RILIS = REPO / ".github" / "workflows" / "rilis.yml"
WORKFLOW_BUILD = REPO / ".github" / "workflows" / "build-exe.yml"

CHANGELOG_CONTOH = """# Changelog

## [Unreleased]

### Added

- Fitur yang belum dirilis.

## [0.2.0] - 2026-12-19

### Added

- Studi kasus.

## [0.1.0] - 2026-12-20

### Added

- Widget Coco.

### Fixed

- Gelembung bicara tidak terpotong.

[0.1.0]: https://github.com/samuel-geraldo/ctrl-coco/releases/tag/v0.1.0
"""


def _muat():
    path = REPO / "scripts" / "catatan_rilis.py"
    spec = importlib.util.spec_from_file_location("catatan_rilis", path)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


# --- isi CHANGELOG untuk satu versi ---


@pytest.mark.parametrize("tag", ["v0.1.0", "0.1.0"])
def test_mengambil_bagian_versi_yang_diminta_saja(tag):
    isi = _muat().bagian_changelog(CHANGELOG_CONTOH, tag)
    assert "- Widget Coco." in isi
    assert "- Gelembung bicara tidak terpotong." in isi
    assert "### Fixed" in isi
    # Bagian versi lain dan tautan di kaki CHANGELOG tidak ikut.
    assert "Studi kasus" not in isi
    assert "belum dirilis" not in isi
    assert "releases/tag" not in isi


def test_versi_tanpa_bagian_di_changelog_ditolak():
    with pytest.raises(ValueError, match="0.3.0"):
        _muat().bagian_changelog(CHANGELOG_CONTOH, "v0.3.0")


def test_unreleased_bukan_versi():
    # Rilis harus menunggu bagian [Unreleased] diganti judul versi dan tanggal.
    with pytest.raises(ValueError):
        _muat().bagian_changelog(CHANGELOG_CONTOH, "Unreleased")


def test_bagian_versi_yang_kosong_ditolak():
    kosong = "## [0.1.0] - 2026-12-20\n\n## [0.0.1] - 2026-01-01\n\n- lama\n"
    with pytest.raises(ValueError, match="kosong"):
        _muat().bagian_changelog(kosong, "v0.1.0")


def test_tag_tanpa_format_versi_ditolak():
    with pytest.raises(ValueError):
        _muat().bagian_changelog(CHANGELOG_CONTOH, "v1")


# --- catatan rilis lengkap ---


def test_catatan_memuat_isi_changelog_cara_memasang_batasan_dan_sha256():
    catatan = _muat().buat_catatan(CHANGELOG_CONTOH, "v0.1.0", "ab" * 32)
    assert "- Widget Coco." in catatan
    assert "## Cara memasang" in catatan
    assert "CtrlCoco.exe" in catatan
    assert "## Batasan yang diketahui" in catatan
    assert "ab" * 32 in catatan
    # Peringatan SmartScreen dijelaskan, karena .exe tidak ditandatangani.
    assert "SmartScreen" in catatan


def test_sha256_harus_64_huruf_heksadesimal():
    with pytest.raises(ValueError):
        _muat().buat_catatan(CHANGELOG_CONTOH, "v0.1.0", "bukan-hash")


def test_cli_menulis_catatan_ke_berkas(tmp_path):
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(CHANGELOG_CONTOH, encoding="utf-8")
    keluaran = tmp_path / "catatan.md"
    kode = _muat().main(
        ["v0.1.0", "--sha256", "cd" * 32, "--changelog", str(changelog), "--out", str(keluaran)]
    )
    assert kode == 0
    assert "- Widget Coco." in keluaran.read_text(encoding="utf-8")


def test_cli_gagal_bila_versi_tidak_ada_di_changelog(tmp_path, capsys):
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(CHANGELOG_CONTOH, encoding="utf-8")
    keluaran = tmp_path / "catatan.md"
    kode = _muat().main(
        ["v0.3.0", "--sha256", "cd" * 32, "--changelog", str(changelog), "--out", str(keluaran)]
    )
    assert kode == 1
    assert not keluaran.exists()
    assert "0.3.0" in capsys.readouterr().out


# --- workflow ---


def test_workflow_rilis_jalan_saat_tag_versi_didorong():
    isi = WORKFLOW_RILIS.read_text(encoding="utf-8")
    assert re.search(r"on:\s*\n\s+push:\s*\n\s+tags:\s*\n\s+- \"v\*\.\*\.\*\"", isi)


def test_workflow_rilis_membangun_exe_lewat_workflow_build_yang_sama():
    # Satu resep build untuk PR dan rilis, jadi .exe rilis sudah lewat uji asap yang sama.
    assert "uses: ./.github/workflows/build-exe.yml" in WORKFLOW_RILIS.read_text(encoding="utf-8")
    assert "workflow_call:" in WORKFLOW_BUILD.read_text(encoding="utf-8")


def test_workflow_rilis_hanya_membuat_draft():
    # Release baru dipublikasikan manual setelah uji manual #46 lulus.
    isi = WORKFLOW_RILIS.read_text(encoding="utf-8")
    assert "gh release create" in isi
    assert "--draft" in isi
    assert "--verify-tag" in isi
    assert "gh release edit" not in isi


def test_workflow_rilis_melampirkan_exe_dan_sha256():
    isi = WORKFLOW_RILIS.read_text(encoding="utf-8")
    assert "CtrlCoco.exe" in isi
    assert "CtrlCoco.exe.sha256" in isi
    assert "scripts/catatan_rilis.py" in isi


def test_izin_tulis_hanya_di_job_draft():
    isi = WORKFLOW_RILIS.read_text(encoding="utf-8")
    bawaan = isi.split("jobs:", 1)[0]
    assert "contents: read" in bawaan
    assert isi.count("contents: write") == 1


# --- gambar di catatan rilis (#167) ---

RAW = "https://raw.githubusercontent.com/samuel-geraldo/ctrl-coco"


def test_gambar_relatif_jadi_tautan_absolut_pada_tag():
    # Halaman Release tidak punya folder repo, jadi path relatif tidak akan tampil.
    teks = (
        '<img src="docs/gambar/coco_animasi.gif" alt="Coco" width="560">\n'
        "![Ringkasan](docs/gambar/ringkasan.png)\n"
    )
    hasil = _muat().tautan_absolut(teks, "v0.1.0")
    assert f'<img src="{RAW}/v0.1.0/docs/gambar/coco_animasi.gif" alt="Coco"' in hasil
    assert f"![Ringkasan]({RAW}/v0.1.0/docs/gambar/ringkasan.png)" in hasil


def test_tautan_yang_sudah_absolut_tidak_diubah():
    teks = '<img src="https://contoh.com/a.png"> ![b](http://contoh.com/b.png) [teks](docs/x.md)'
    assert _muat().tautan_absolut(teks, "v0.1.0") == teks


def test_catatan_memakai_gambar_absolut():
    changelog = CHANGELOG_CONTOH.replace(
        "- Widget Coco.", "- Widget Coco.\n\n![Coco](docs/gambar/widget_senang.png)"
    )
    catatan = _muat().buat_catatan(changelog, "v0.1.0", "ab" * 32)
    assert f"![Coco]({RAW}/v0.1.0/docs/gambar/widget_senang.png)" in catatan


def test_semua_gambar_di_changelog_ada_di_repo():
    # Gambar yang disebut CHANGELOG harus benar-benar ada, supaya tidak tampil rusak.
    changelog = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
    paths = re.findall(r'<img src="([^"]+)"', changelog) + re.findall(
        r"!\[[^\]]*\]\(([^)\s]+)\)", changelog
    )
    assert paths, "CHANGELOG belum bergambar"
    for path in paths:
        assert not path.startswith("http"), path
        assert (REPO / path).is_file(), path


def test_batasan_tidak_lagi_menyebut_sprite_sementara():
    # Sejak #165 gambar Coco dibuat dengan AI, bukan sprite sementara buatan skrip.
    assert "sementara" not in _muat().BATASAN
