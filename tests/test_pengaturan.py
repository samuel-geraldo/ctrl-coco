"""Tes pengaturan yang diingat: posisi Coco dan pilihan jalan-jalan (#187)."""
import json

import pytest
from PySide6.QtCore import QPoint

from ctrlcoco import __main__ as titik_masuk
from ctrlcoco import widget as widget_module
from ctrlcoco.pengaturan import NAMA_FILE, Pengaturan, baca, path_untuk, simpan
from ctrlcoco.widget import CocoWidget

# --- baca dan simpan (tanpa Qt) ---


def test_path_di_samping_database(tmp_path):
    assert path_untuk(tmp_path / "ctrlcoco.db") == tmp_path / NAMA_FILE
    assert NAMA_FILE == "pengaturan.json"


def test_bawaan_bila_file_tidak_ada(tmp_path):
    assert baca(tmp_path / NAMA_FILE) == Pengaturan(x=None, y=None, jalan_jalan=False)


def test_simpan_lalu_baca(tmp_path):
    path = tmp_path / NAMA_FILE
    simpan(path, Pengaturan(x=120, y=-40, jalan_jalan=True))
    assert baca(path) == Pengaturan(x=120, y=-40, jalan_jalan=True)
    assert json.loads(path.read_text(encoding="utf-8")) == {
        "x": 120, "y": -40, "jalan_jalan": True
    }


@pytest.mark.parametrize(
    "isi",
    [
        "bukan json",
        "[1, 2]",
        '{"x": "kiri", "y": 3, "jalan_jalan": "ya"}',
        '{"x": true, "y": 3}',
        '{"x": 1.5, "y": 3}',
        "",
    ],
)
def test_file_rusak_atau_aneh_memakai_bawaan(tmp_path, isi):
    path = tmp_path / NAMA_FILE
    path.write_text(isi, encoding="utf-8")
    hasil = baca(path)
    assert hasil.jalan_jalan is False
    assert (hasil.x, hasil.y) == (None, None)


def test_posisi_hanya_dipakai_bila_x_dan_y_ada(tmp_path):
    path = tmp_path / NAMA_FILE
    path.write_text('{"x": 10, "jalan_jalan": true}', encoding="utf-8")
    assert baca(path) == Pengaturan(x=None, y=None, jalan_jalan=True)


def test_simpan_ke_folder_yang_tidak_ada_tidak_melempar(tmp_path):
    simpan(tmp_path / "tidak" / "ada" / NAMA_FILE, Pengaturan(1, 2, False))


def test_simpan_menimpa_utuh(tmp_path):
    path = tmp_path / NAMA_FILE
    simpan(path, Pengaturan(1, 2, True))
    simpan(path, Pengaturan(3, 4, False))
    assert baca(path) == Pengaturan(3, 4, False)
    assert [p.name for p in tmp_path.iterdir()] == [NAMA_FILE]  # tanpa file sementara


# --- widget ---


@pytest.fixture
def buat(app, conn):
    dibuat = []

    def buat_widget(path):
        w = CocoWidget(conn, pengaturan_path=path)
        dibuat.append(w)
        return w

    yield buat_widget
    for w in dibuat:
        w.close()


def test_widget_tanpa_path_tidak_menyimpan(app, conn, tmp_path):
    w = CocoWidget(conn)
    try:
        w.simpan_pengaturan()  # tidak melempar, tidak menulis apa pun
    finally:
        w.close()
    assert list(tmp_path.iterdir()) == []


def test_widget_memakai_posisi_tersimpan(buat, tmp_path, monkeypatch):
    path = tmp_path / NAMA_FILE
    simpan(path, Pengaturan(x=150, y=90, jalan_jalan=False))
    monkeypatch.setattr(widget_module, "posisi_di_layar", lambda titik: True)
    w = buat(path)
    assert (w.x(), w.y()) == (150, 90)
    assert w.jalan_jalan is False


def test_posisi_di_luar_semua_layar_diabaikan(buat, tmp_path, monkeypatch):
    path = tmp_path / NAMA_FILE
    simpan(path, Pengaturan(x=99999, y=99999, jalan_jalan=False))
    monkeypatch.setattr(widget_module, "posisi_di_layar", lambda titik: False)
    w = buat(path)
    assert (w.x(), w.y()) != (99999, 99999)


def test_widget_menyalakan_jalan_jalan_tersimpan(buat, tmp_path):
    path = tmp_path / NAMA_FILE
    simpan(path, Pengaturan(x=None, y=None, jalan_jalan=True))
    w = buat(path)
    assert w.jalan_jalan is True
    assert w.jalan_timer.isActive()


def test_mengubah_jalan_jalan_langsung_disimpan(buat, tmp_path):
    path = tmp_path / NAMA_FILE
    w = buat(path)
    w.atur_jalan_jalan(True)
    assert baca(path).jalan_jalan is True
    w.atur_jalan_jalan(False)
    assert baca(path).jalan_jalan is False


def test_simpan_pengaturan_mencatat_posisi_sekarang(buat, tmp_path):
    path = tmp_path / NAMA_FILE
    w = buat(path)
    w.move(222, 111)
    w.simpan_pengaturan()
    hasil = baca(path)
    assert (hasil.x, hasil.y) == (222, 111)


def test_selesai_diseret_menyimpan_posisi(buat, tmp_path):
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent

    path = tmp_path / NAMA_FILE
    w = buat(path)
    w.move(100, 100)

    def kejadian(jenis, global_pos, tombol):
        return QMouseEvent(jenis, QPointF(5, 5), QPointF(global_pos), tombol, tombol,
                           Qt.NoModifier)

    w.mousePressEvent(kejadian(QEvent.MouseButtonPress, QPoint(105, 105), Qt.LeftButton))
    w.mouseMoveEvent(kejadian(QEvent.MouseMove, QPoint(205, 155), Qt.LeftButton))
    w.mouseReleaseEvent(kejadian(QEvent.MouseButtonRelease, QPoint(205, 155), Qt.LeftButton))
    hasil = baca(path)
    assert (hasil.x, hasil.y) == (w.x(), w.y()) == (200, 150)


def test_klik_tanpa_seret_tidak_menulis_file(buat, tmp_path):
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent

    path = tmp_path / NAMA_FILE
    w = buat(path)

    def kejadian(jenis):
        return QMouseEvent(jenis, QPointF(5, 5), QPointF(50, 50), Qt.LeftButton,
                           Qt.LeftButton, Qt.NoModifier)

    w.mousePressEvent(kejadian(QEvent.MouseButtonPress))
    w.mouseReleaseEvent(kejadian(QEvent.MouseButtonRelease))
    assert not path.exists()


# --- main ---


def test_main_menyimpan_pengaturan_saat_keluar(app, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QApplication

    monkeypatch.setattr(QApplication, "exec", staticmethod(lambda *a: 0))
    db_path = tmp_path / "ctrlcoco.db"
    assert titik_masuk.main(["--db", str(db_path)]) == 0
    hasil = baca(tmp_path / NAMA_FILE)
    assert hasil.jalan_jalan is False
    assert hasil.x is not None and hasil.y is not None
