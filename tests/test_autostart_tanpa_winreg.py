"""Tanpa winreg (di luar Windows) CtrlCoco tetap bisa diimpor; jalan otomatis nonaktif (#150)."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

from ctrlcoco import autostart

EXE = r"C:\Apps\CtrlCoco\CtrlCoco.exe"
# Folder src: proses anak tidak membaca `pythonpath` dari pytest.ini, jadi diberikan lewat env.
SRC = Path(autostart.__file__).resolve().parents[1]


@pytest.fixture
def tanpa_winreg_sebagai_exe(monkeypatch):
    """Tiru .exe yang berjalan di sistem yang tidak punya winreg."""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", EXE)
    monkeypatch.setattr(autostart, "winreg", None)


def test_autostart_dan_widget_bisa_diimpor_tanpa_winreg():
    # Proses terpisah: sys.modules["winreg"] = None membuat `import winreg` gagal,
    # di Windows maupun di luar Windows, tanpa mengganggu tes lain.
    kode = (
        "import sys; sys.modules['winreg'] = None\n"
        "from ctrlcoco import autostart, widget\n"
        "print(autostart.tersedia())\n"
    )
    env = {**os.environ, "PYTHONPATH": str(SRC), "QT_QPA_PLATFORM": "offscreen"}
    hasil = subprocess.run(
        [sys.executable, "-c", kode], capture_output=True, text=True, timeout=60, env=env
    )
    assert hasil.returncode == 0, hasil.stderr
    assert hasil.stdout.strip() == "False"


def test_tanpa_winreg_jalan_otomatis_tidak_tersedia(tanpa_winreg_sebagai_exe):
    assert autostart.tersedia() is False


def test_tanpa_winreg_status_mati_tanpa_error(tanpa_winreg_sebagai_exe):
    assert autostart.aktif() is False


def test_tanpa_winreg_nyalakan_ditolak_dengan_pesan_jelas(tanpa_winreg_sebagai_exe):
    with pytest.raises(RuntimeError, match="Windows"):
        autostart.nyalakan()


def test_tanpa_winreg_matikan_tidak_error(tanpa_winreg_sebagai_exe):
    autostart.matikan()
