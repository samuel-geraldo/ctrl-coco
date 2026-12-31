"""Jendela Cari (#171): cari judul task, nama area, dan catatan log harian.

Hasil diperbarui setiap kali kata pencarian berubah. Aturan pencarian ada di data.cari.
"""
import sqlite3
from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QLabel, QLineEdit, QListWidget, QVBoxLayout, QWidget

from ctrlcoco.data import BATAS_CARI, DATE_FORMAT, TIME_FORMAT, cari

PETUNJUK = "Ketik untuk mencari task, area, atau catatan log."


def _tanggal(teks: str, fmt: str, tampil: str) -> str:
    return datetime.strptime(teks, fmt).strftime(tampil)


def teks_hasil(hasil) -> str:
    """Satu baris daftar hasil, misalnya "Log 07/03/2026 · Istirahat"."""
    if hasil["jenis"] == "log":
        return f"Log {_tanggal(hasil['waktu'], DATE_FORMAT, '%d/%m/%Y')} · {hasil['judul']}"
    status = "selesai" if hasil["status"] == "done" else "belum selesai"
    teks = f"Task · {hasil['judul']} · {hasil['area']} · {status}"
    if hasil["deadline"] is not None:
        teks += f" · deadline {_tanggal(hasil['deadline'], TIME_FORMAT, '%d/%m/%Y %H:%M')}"
    return teks


class JendelaCari(QDialog):
    """Jendela pencarian; hanya membaca database."""

    def __init__(
        self,
        conn: sqlite3.Connection,
        parent: QWidget | None = None,
        batas: int = BATAS_CARI,
    ):
        super().__init__(parent)
        self.conn = conn
        self._batas = batas
        self.setWindowTitle("Cari")
        # Dihapus dari memori setelah ditutup, supaya tidak menumpuk.
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.resize(520, 360)

        self.kata_edit = QLineEdit()
        self.kata_edit.setPlaceholderText("Contoh: laporan, Kuliah, SQL")
        self.kata_edit.setClearButtonEnabled(True)
        self.info_label = QLabel(PETUNJUK)
        self.info_label.setTextFormat(Qt.PlainText)  # kata diketik pengguna
        self.info_label.setWordWrap(True)
        self.hasil_list = QListWidget()

        layout = QVBoxLayout(self)
        layout.addWidget(self.kata_edit)
        layout.addWidget(self.info_label)
        layout.addWidget(self.hasil_list)

        self.kata_edit.textChanged.connect(self.perbarui)

    def perbarui(self) -> None:
        """Cari ulang dengan kata saat ini dan isi daftar hasil."""
        self.hasil_list.clear()
        kata = self.kata_edit.text().strip()
        if not kata:
            self.info_label.setText(PETUNJUK)
            return
        try:
            hasil = cari(self.conn, kata, self._batas)
        except sqlite3.Error as e:  # misalnya database terkunci
            self.info_label.setText(f"Pencarian gagal: {e}")
            return
        self.hasil_list.addItems([teks_hasil(h) for h in hasil])
        if not hasil:
            self.info_label.setText(f'Tidak ada hasil untuk "{kata}"')
        elif len(hasil) >= self._batas:
            self.info_label.setText(
                f"{len(hasil)} hasil teratas. Perjelas kata pencarian untuk hasil lain."
            )
        else:
            self.info_label.setText(f"{len(hasil)} hasil")
