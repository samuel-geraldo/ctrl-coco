"""Penjaga docs/studi-kasus.md (#85): contoh SQL sama dengan analytics.py, dan ditautkan."""
import re
from pathlib import Path

from ctrlcoco import analytics

REPO = Path(__file__).resolve().parents[1]
DOKUMEN = (REPO / "docs" / "studi-kasus.md").read_text(encoding="utf-8")


def contoh_sql():
    return [s.strip() for s in re.findall(r"```sql\n(.*?)```", DOKUMEN, re.DOTALL)]


def kueri_analytics():
    return {
        nama: nilai.strip()
        for nama, nilai in vars(analytics).items()
        if nama.startswith("_SQL_")
    }


def test_tiap_contoh_sql_sama_persis_dengan_kueri_analytics():
    asing = [s for s in contoh_sql() if s not in kueri_analytics().values()]
    assert asing == []


def test_semua_kueri_analytics_dicontohkan():
    contoh = contoh_sql()
    hilang = [nama for nama, sql in kueri_analytics().items() if sql not in contoh]
    assert hilang == []


def test_readme_menautkan_studi_kasus():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert "](docs/studi-kasus.md)" in readme


def test_tautan_relatif_di_studi_kasus_ada_berkasnya():
    tautan = re.findall(r"\]\(([^)#:]+)\)", DOKUMEN)
    assert tautan
    assert [t for t in tautan if not (REPO / "docs" / t).is_file()] == []


def test_studi_kasus_menampilkan_gambar_ringkasan_dan_tinjauan():
    # #85: tangkapan layar dari data demo, dibuat scripts/tangkapan_layar.py.
    gambar = re.findall(r"!\[[^\]]+\]\(([^)]+)\)", DOKUMEN)
    assert "gambar/ringkasan.png" in gambar
    assert "gambar/tinjauan.png" in gambar
