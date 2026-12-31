"""Tes Coco jalan-jalan di atas taskbar (#185)."""
import pytest
from PySide6.QtCore import QRect

from ctrlcoco import widget as widget_module
from ctrlcoco.jalan import LANGKAH_PX, boleh_jalan, langkah_jalan
from ctrlcoco.widget import CocoWidget

# --- perhitungan langkah (tanpa Qt) ---


def test_maju_ke_kanan():
    assert langkah_jalan(100, 1, 0, 500, 5) == (105, 1)


def test_maju_ke_kiri():
    assert langkah_jalan(100, -1, 0, 500, 5) == (95, -1)


def test_berbalik_di_tepi_kanan():
    assert langkah_jalan(498, 1, 0, 500, 5) == (500, -1)


def test_berbalik_di_tepi_kiri():
    assert langkah_jalan(3, -1, 0, 500, 5) == (0, 1)


def test_di_luar_batas_ditarik_masuk():
    # Misalnya Coco baru diseret ke luar jalur, atau layar berganti ukuran.
    assert langkah_jalan(900, 1, 0, 500, 5) == (500, -1)
    assert langkah_jalan(-50, -1, 0, 500, 5) == (0, 1)


def test_jalur_lebih_sempit_dari_coco_tetap_di_kiri():
    assert langkah_jalan(10, 1, 0, -20, 5) == (0, 1)


def test_langkah_bawaan_kecil():
    assert 1 <= LANGKAH_PX <= 5


@pytest.mark.parametrize(
    "mood, merayakan, bereaksi, diseret, harapan",
    [
        ("senang", False, False, False, True),
        ("waspada", False, False, False, False),
        ("tidur", False, False, False, False),
        ("senang", True, False, False, False),
        ("senang", False, True, False, False),
        ("senang", False, False, True, False),
    ],
)
def test_boleh_jalan(mood, merayakan, bereaksi, diseret, harapan):
    assert boleh_jalan(mood, merayakan, bereaksi, diseret) is harapan


# --- widget ---

LAYAR = QRect(0, 0, 1000, 700)  # tanpa taskbar: y 0 sampai 699


@pytest.fixture
def w(app, conn, monkeypatch):
    widget = CocoWidget(conn)
    monkeypatch.setattr(widget, "_area_layar", lambda: LAYAR)
    widget.mood = "senang"
    widget.move(300, 100)
    yield widget
    widget.close()


def test_bawaan_tidak_jalan_jalan(w):
    assert w.jalan_jalan is False
    assert not w.jalan_timer.isActive()


def test_menu_coco_jalan_jalan_bercentang(w, monkeypatch):
    from tests.test_widget import buka_menu

    aksi = [a for a in buka_menu(w, monkeypatch) if a.text() == "Coco jalan-jalan"]
    assert len(aksi) == 1
    assert aksi[0].isCheckable() and not aksi[0].isChecked()
    aksi[0].trigger()
    assert w.jalan_jalan is True
    assert w.jalan_timer.isActive()
    aksi = [a for a in buka_menu(w, monkeypatch) if a.text() == "Coco jalan-jalan"]
    assert aksi[0].isChecked()
    aksi[0].trigger()
    assert w.jalan_jalan is False
    assert not w.jalan_timer.isActive()


def test_langkah_turun_ke_atas_taskbar_lalu_bergerak(w):
    w.atur_jalan_jalan(True)
    w.langkah()
    assert w.y() == LAYAR.bottom() + 1 - w.height()
    assert w.x() == 300 + LANGKAH_PX
    w.langkah()
    assert w.x() == 300 + 2 * LANGKAH_PX


def test_berbalik_di_tepi_layar(w):
    w.atur_jalan_jalan(True)
    kanan = LAYAR.right() + 1 - w.width()
    w.move(kanan - 1, 100)
    w.langkah()
    assert w.x() == kanan
    w.langkah()
    assert w.x() == kanan - LANGKAH_PX


def test_tidak_bergerak_saat_waspada(w):
    w.atur_jalan_jalan(True)
    w.mood = "waspada"
    w.langkah()
    assert (w.x(), w.y()) == (300, 100)


def test_tidak_bergerak_saat_diseret(w):
    w.atur_jalan_jalan(True)
    w._drag_offset = object()
    w.langkah()
    assert (w.x(), w.y()) == (300, 100)


def test_tidak_bergerak_bila_dimatikan(w):
    w.langkah()
    assert (w.x(), w.y()) == (300, 100)


def test_berjalan_memakai_frame_lompat(w):
    w.atur_jalan_jalan(True)
    w.langkah()
    assert w._frames_aktif() is w._frames_lompat
    w.mood = "waspada"
    assert w._frames_aktif() is w._frames["waspada"]


def test_frame_kembali_normal_setelah_dimatikan(w):
    w.atur_jalan_jalan(True)
    w.langkah()
    w.atur_jalan_jalan(False)
    assert w._frames_aktif() is w._frames["senang"]


def test_timer_memanggil_langkah(w):
    assert w.jalan_timer.interval() == widget_module.INTERVAL_JALAN_MS
