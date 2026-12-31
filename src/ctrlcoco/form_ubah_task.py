"""Form Ubah task (#154): pilih task yang belum selesai, ubah isinya, atau hapus.

Isian (area, judul, deadline, tombol cepat) sama dengan form tambah task, jadi kelas ini
turunan FormTambahTask. Aturan dan penyimpanan ada di data.ubah_task dan data.hapus_task.
"""
import sqlite3
from collections.abc import Callable
from datetime import datetime

from PySide6.QtCore import QDateTime, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QMessageBox,
    QWidget,
)

from ctrlcoco.data import TIME_FORMAT, hapus_task, list_todo_untuk_selesai, ubah_task
from ctrlcoco.form_task import PILIHAN_ULANGI, FormTambahTask

TEKS_KOSONG = "Tidak ada task yang bisa diubah"
# Data tiap baris pilihan selain id (Qt.UserRole): isi lama untuk mengisi form.
_PERAN_ISI = Qt.UserRole + 1
_TEKS_ULANGI = {nilai: teks for teks, nilai in PILIHAN_ULANGI}


class FormUbahTask(FormTambahTask):
    """Form untuk mengubah atau menghapus satu task 'todo'."""

    def __init__(
        self,
        conn: sqlite3.Connection,
        parent: QWidget | None = None,
        jam: Callable[[], datetime] = datetime.now,
    ):
        super().__init__(conn, parent, jam)
        self.setWindowTitle("Ubah task")

        self.pilih_combo = QComboBox()
        self.kosong_label = QLabel(TEKS_KOSONG)
        self.kosong_label.hide()
        pilihan = QFormLayout()
        pilihan.addRow("Task", self.pilih_combo)
        self.layout().insertLayout(0, pilihan)
        self.layout().insertWidget(1, self.kosong_label)

        kotak = self.tombol_simpan.parent()
        assert isinstance(kotak, QDialogButtonBox)
        self.tombol_hapus = kotak.addButton("Hapus task", QDialogButtonBox.DestructiveRole)
        self.tombol_hapus.setAutoDefault(False)  # Enter tetap berarti Simpan
        self.tombol_hapus.clicked.connect(self.hapus)

        # Bila daftar area gagal dibaca, FormTambahTask sudah menampilkan error dan
        # menonaktifkan Simpan; form ini ikut tidak bisa dipakai.
        if not self.tombol_simpan.isEnabled():
            self.tombol_hapus.setEnabled(False)
            return

        self.pilih_combo.currentIndexChanged.connect(self._isi_dari_pilihan)
        gagal = self._isi_daftar()
        if gagal:
            self._tampilkan_error(gagal)

    def _isi_daftar(self) -> str | None:
        """Baca task 'todo' dan isi pilihan dari awal. Pesan error, atau None."""
        self.pilih_combo.blockSignals(True)
        self.pilih_combo.clear()
        self.pilih_combo.blockSignals(False)
        try:
            tasks = list_todo_untuk_selesai(self.conn)
        except sqlite3.Error as e:  # misalnya database terkunci
            self._atur_tombol(False)
            return f"Daftar task gagal dibaca: {e}"

        self.pilih_combo.blockSignals(True)
        for t in tasks:
            deadline = t["deadline"] or "tanpa deadline"
            teks = f"{t['title']} · {t['area']} · {deadline}"
            if t["pengulangan"] is not None:
                teks += f" · {_TEKS_ULANGI[t['pengulangan']].lower()}"
            self.pilih_combo.addItem(teks, t["id"])
            self.pilih_combo.setItemData(
                self.pilih_combo.count() - 1,
                (t["area"], t["title"], t["deadline"], t["pengulangan"]),
                _PERAN_ISI,
            )
        self.pilih_combo.blockSignals(False)

        self.kosong_label.setVisible(not tasks)
        self._atur_tombol(bool(tasks))
        if tasks:
            self.pilih_combo.setCurrentIndex(0)
            self._isi_dari_pilihan()
        return None

    def _atur_tombol(self, aktif: bool) -> None:
        self.tombol_simpan.setEnabled(aktif)
        self.tombol_hapus.setEnabled(aktif)

    def _isi_dari_pilihan(self) -> None:
        """Salin isi task terpilih ke isian area, judul, deadline, dan pengulangan."""
        isi = self.pilih_combo.currentData(_PERAN_ISI)
        if isi is None:
            return
        area, judul, deadline, pengulangan = isi
        self.area_combo.setCurrentText(area)
        self.ulangi_combo.setCurrentIndex(self.ulangi_combo.findData(pengulangan))
        self.judul_edit.setText(judul)
        if deadline is None:
            self.tanpa_deadline_check.setChecked(True)
        else:
            self.deadline_edit.setDateTime(
                QDateTime(datetime.strptime(deadline, TIME_FORMAT))
            )
            self.tanpa_deadline_check.setChecked(False)
        self.error_label.hide()

    def _task_terpilih(self) -> int | None:
        return self.pilih_combo.currentData(Qt.UserRole)

    def _gagal(self, e: Exception) -> None:
        """Tampilkan error. Task yang sudah hilang atau selesai: muat ulang daftarnya."""
        if isinstance(e, ValueError):
            pesan = str(e)
            if "Task tidak ditemukan" in pesan or "sudah selesai" in pesan:
                gagal = self._isi_daftar()
                if gagal:
                    pesan = f"{pesan}\n{gagal}"
            self._tampilkan_error(pesan)
        else:
            self._tampilkan_error(f"Gagal menyimpan ke database: {e}")

    def simpan(self) -> None:
        """Simpan perubahan task terpilih. Berhasil: form ditutup. Gagal: pesan di form."""
        task_id = self._task_terpilih()
        if task_id is None:
            return
        try:
            ubah_task(
                self.conn,
                task_id,
                self.area_combo.currentText(),
                self.judul_edit.text(),
                self._teks_deadline(),
                self.ulangi_combo.currentData(),
            )
        except (ValueError, sqlite3.Error) as e:
            self._gagal(e)
            return
        self.accept()

    def hapus(self) -> None:
        """Hapus task terpilih setelah dikonfirmasi."""
        task_id = self._task_terpilih()
        if task_id is None:
            return
        judul = self.pilih_combo.currentData(_PERAN_ISI)[1]
        jawaban = QMessageBox.question(
            self,
            "Hapus task",
            f'Hapus task "{judul}"? Ini tidak bisa dibatalkan.',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if jawaban != QMessageBox.Yes:
            return
        try:
            hapus_task(self.conn, task_id)
        except (ValueError, sqlite3.Error) as e:
            self._gagal(e)
            return
        self.accept()
