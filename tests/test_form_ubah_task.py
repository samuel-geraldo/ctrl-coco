"""Tes form Ubah task (#154) tanpa layar: isian diubah dan tombol diklik lewat kode."""
import sqlite3
from datetime import datetime

import pytest
import shiboken6
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QMessageBox

from ctrlcoco import data
from ctrlcoco import form_ubah_task as form_module
from ctrlcoco.form_ubah_task import TEKS_KOSONG, FormUbahTask

NOW = datetime(2026, 3, 10, 9, 30)


@pytest.fixture
def tiga_task(conn):
    kuliah = data.add_area(conn, "Kuliah")
    magang = data.add_area(conn, "Magang")
    data.add_task(conn, magang, "Rapat", now=NOW)                          # id 1, tanpa deadline
    data.add_task(conn, kuliah, "Laporan", "2026-03-12 23:59", now=NOW)    # id 2
    data.add_task(conn, kuliah, "Kuis", "2026-03-11 08:00", now=NOW)       # id 3
    return conn


@pytest.fixture
def buat_form(app):
    dibuat = []

    def buat(conn):
        f = FormUbahTask(conn, jam=lambda: NOW)
        f.show()
        dibuat.append(f)
        return f

    yield buat
    for f in dibuat:
        if shiboken6.isValid(f):
            f.close()


@pytest.fixture
def jawab(monkeypatch):
    """Tiru jawaban kotak konfirmasi hapus; catat pertanyaannya."""
    ditanya = []

    def atur(jawaban):
        def question(*args, **kwargs):
            ditanya.append(args)
            return jawaban
        monkeypatch.setattr(QMessageBox, "question", staticmethod(question))
        return ditanya

    return atur


def daftar(form):
    return [form.pilih_combo.itemText(i) for i in range(form.pilih_combo.count())]


def pilih(form, judul):
    for i in range(form.pilih_combo.count()):
        if form.pilih_combo.itemText(i).startswith(judul + " ·"):
            form.pilih_combo.setCurrentIndex(i)
            return
    raise AssertionError(f"tidak ada di daftar: {judul}")


def isian(form):
    deadline = (
        None if form.tanpa_deadline_check.isChecked()
        else form.deadline_edit.dateTime().toPython().strftime("%Y-%m-%d %H:%M")
    )
    return form.area_combo.currentText(), form.judul_edit.text(), deadline


def baris(conn, task_id):
    r = conn.execute(
        "SELECT area.name, task.title, task.deadline FROM task"
        " JOIN area ON area.id = task.area_id WHERE task.id = ?",
        (task_id,),
    ).fetchone()
    return tuple(r) if r else None


def test_judul_jendela_dan_tombol(tiga_task, buat_form):
    f = buat_form(tiga_task)
    assert f.windowTitle() == "Ubah task"
    assert f.tombol_simpan.text() == "Simpan"
    assert f.tombol_hapus.text() == "Hapus task"


def test_daftar_task_todo_urut_deadline(tiga_task, buat_form):
    data.complete_task(tiga_task, 3, now=NOW)  # yang selesai tidak ikut
    f = buat_form(tiga_task)
    assert daftar(f) == [
        "Laporan · Kuliah · 2026-03-12 23:59",
        "Rapat · Magang · tanpa deadline",
    ]


def test_task_pertama_langsung_terisi(tiga_task, buat_form):
    f = buat_form(tiga_task)
    assert isian(f) == ("Kuliah", "Kuis", "2026-03-11 08:00")


def test_memilih_task_mengisi_isian(tiga_task, buat_form):
    f = buat_form(tiga_task)
    pilih(f, "Rapat")
    assert isian(f) == ("Magang", "Rapat", None)
    assert not f.deadline_edit.isEnabled()
    pilih(f, "Laporan")
    assert isian(f) == ("Kuliah", "Laporan", "2026-03-12 23:59")
    assert f.deadline_edit.isEnabled()


def test_simpan_mengubah_task_terpilih_dan_menutup_form(tiga_task, buat_form):
    f = buat_form(tiga_task)
    pilih(f, "Laporan")
    f.judul_edit.setText("Laporan akhir")
    f.area_combo.setCurrentText("Magang")
    f.pilih_cepat("besok")  # 2026-03-11 23:59
    f.tombol_simpan.click()
    assert f.result() == QDialog.Accepted
    assert baris(tiga_task, 2) == ("Magang", "Laporan akhir", "2026-03-11 23:59")
    assert baris(tiga_task, 3) == ("Kuliah", "Kuis", "2026-03-11 08:00")


def test_simpan_tanpa_deadline(tiga_task, buat_form):
    f = buat_form(tiga_task)
    pilih(f, "Laporan")
    f.tanpa_deadline_check.setChecked(True)
    f.tombol_simpan.click()
    assert baris(tiga_task, 2)[2] is None


def test_simpan_tidak_membuat_task_baru(tiga_task, buat_form):
    f = buat_form(tiga_task)
    f.tombol_simpan.click()
    assert tiga_task.execute("SELECT COUNT(*) FROM task").fetchone()[0] == 3


def test_judul_kosong_tampil_error_dan_form_tetap_terbuka(tiga_task, buat_form):
    f = buat_form(tiga_task)
    f.judul_edit.setText("  ")
    f.tombol_simpan.click()
    assert f.isVisible()
    assert f.error_label.text() == "Judul task wajib diisi"
    assert baris(tiga_task, 3) == ("Kuliah", "Kuis", "2026-03-11 08:00")


def test_task_hilang_saat_simpan_tampil_error_dan_daftar_dimuat_ulang(tiga_task, buat_form):
    f = buat_form(tiga_task)
    pilih(f, "Kuis")
    data.hapus_task(tiga_task, 3)  # dihapus dari jalur lain
    f.tombol_simpan.click()
    assert f.isVisible()
    assert "Task tidak ditemukan" in f.error_label.text()
    assert not any(t.startswith("Kuis") for t in daftar(f))


def test_error_database_saat_simpan_tampil_di_form(tiga_task, buat_form, monkeypatch):
    f = buat_form(tiga_task)

    def terkunci(*args, **kwargs):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(form_module, "ubah_task", terkunci)
    f.tombol_simpan.click()
    assert f.isVisible()
    assert "database is locked" in f.error_label.text()


def test_hapus_setelah_konfirmasi_ya(tiga_task, buat_form, jawab):
    ditanya = jawab(QMessageBox.Yes)
    f = buat_form(tiga_task)
    pilih(f, "Laporan")
    f.tombol_hapus.click()
    assert f.result() == QDialog.Accepted
    assert baris(tiga_task, 2) is None
    assert len(ditanya) == 1
    assert "Laporan" in ditanya[0][2]  # (parent, judul, teks, ...)


def test_hapus_dibatalkan_bila_jawab_tidak(tiga_task, buat_form, jawab):
    jawab(QMessageBox.No)
    f = buat_form(tiga_task)
    pilih(f, "Laporan")
    f.tombol_hapus.click()
    assert f.isVisible()
    assert baris(tiga_task, 2) == ("Kuliah", "Laporan", "2026-03-12 23:59")


def test_tanpa_task_todo_tampil_teks_kosong_dan_tombol_nonaktif(conn, buat_form):
    f = buat_form(conn)
    assert f.kosong_label.isVisible()
    assert f.kosong_label.text() == TEKS_KOSONG
    assert not f.tombol_simpan.isEnabled()
    assert not f.tombol_hapus.isEnabled()


def test_error_database_saat_form_dibuat(tiga_task, app, monkeypatch):
    def terkunci(conn):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(form_module, "list_todo_untuk_selesai", terkunci)
    f = FormUbahTask(tiga_task)
    try:
        assert "database is locked" in f.error_label.text()
        assert not f.tombol_simpan.isEnabled()
        assert not f.tombol_hapus.isEnabled()
    finally:
        f.close()


def test_batal_tidak_mengubah_database(tiga_task, buat_form):
    f = buat_form(tiga_task)
    f.judul_edit.setText("Diubah tapi batal")
    f.tombol_batal.click()
    assert f.result() == QDialog.Rejected
    assert baris(tiga_task, 3) == ("Kuliah", "Kuis", "2026-03-11 08:00")


def test_id_task_disimpan_di_daftar_bukan_ditampilkan(tiga_task, buat_form):
    f = buat_form(tiga_task)
    assert [f.pilih_combo.itemData(i, Qt.UserRole) for i in range(3)] == [3, 2, 1]
