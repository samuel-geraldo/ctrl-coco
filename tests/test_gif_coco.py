"""GIF animasi Coco untuk README dan CHANGELOG (#167)."""
import importlib.util
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
GIF = REPO / "docs" / "gambar" / "coco_animasi.gif"
EKSPRESI = ("tidur", "senang", "waspada", "lompat")


def test_gif_ada_dan_berawalan_gif():
    assert GIF.read_bytes()[:6] in (b"GIF87a", b"GIF89a")


def test_readme_menampilkan_gif():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert 'src="docs/gambar/coco_animasi.gif"' in readme


def _alat():
    pytest.importorskip("PIL")  # Pillow hanya ada di requirements-tools.txt, bukan di CI
    spec = importlib.util.spec_from_file_location("buat_gif", REPO / "tools" / "buat_gif.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def test_gif_beranimasi_berulang_dan_berlatar_tembus_pandang():
    _alat()
    from PIL import Image

    with Image.open(GIF) as gif:
        assert gif.n_frames == 12
        assert gif.info.get("loop") == 0  # berulang terus
        assert "transparency" in gif.info


def test_buat_ulang_sama_dengan_gif_di_repo(tmp_path):
    # GIF di repo selalu hasil skrip dari sprite yang ada, bukan gambar lama.
    alat = _alat()
    tujuan = alat.buat_gif(tmp_path / "coco.gif")
    assert tujuan.read_bytes() == GIF.read_bytes()


def test_urutan_ekspresi():
    assert _alat().EKSPRESI == EKSPRESI
