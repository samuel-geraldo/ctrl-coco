import argparse
import sqlite3
import sys
from datetime import date
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMessageBox

from ctrlcoco import cadangan, db, pengaturan
from ctrlcoco.widget import CocoWidget


def _cadangkan(conn: sqlite3.Connection, path) -> None:
    """Cadangan harian sebelum migrasi. Gagal mencadangkan tidak boleh menghalangi startup."""
    try:
        cadangan.buat_cadangan(conn, cadangan.folder_untuk(path), date.today())
    except (OSError, sqlite3.Error) as e:
        print(f"CtrlCoco: cadangan database tidak dibuat ({e})", file=sys.stderr)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="ctrlcoco")
    parser.add_argument("--db", help="path database (bawaan: folder AppData)")
    args = parser.parse_args(argv)

    # QApplication dibuat lebih dulu, karena QMessageBox di bawah membutuhkannya.
    # Jika sudah ada (misalnya saat tes), pakai yang itu: Qt hanya mengizinkan satu.
    app = QApplication.instance() or QApplication(sys.argv[:1])

    if args.db is not None:
        path = args.db  # folder AppData tidak disentuh sama sekali
    else:
        # default_db_path membuat folder %APPDATA%\CtrlCoco; bisa gagal karena izin
        # ditolak, disk penuh, dan sejenisnya. Hanya OSError yang ditangkap di sini:
        # error lain adalah bug dan harus tetap terlihat.
        try:
            path = db.default_db_path()
        except OSError as e:
            lokasi = f"\n\nLokasi: {e.filename}" if e.filename else ""
            QMessageBox.critical(
                None,
                "CtrlCoco",
                f"Folder data tidak bisa dibuat.{lokasi}\n\nPenyebab: {e.strerror or e}",
            )
            return 1

    conn = None
    penyebab = None
    sudah_ada = Path(path).exists()  # database baru belum punya isi untuk dicadangkan
    try:
        conn = db.connect(path)
        if sudah_ada:
            _cadangkan(conn, path)
        try:
            db.init_db(conn)
        except ValueError as e:  # migrasi menolak baris bertanggal rusak
            penyebab = e
    except sqlite3.Error as e:  # bukan database, rusak, atau terkunci
        penyebab = e

    if penyebab is not None:
        QMessageBox.critical(
            None,
            "CtrlCoco",
            f"Database tidak bisa dibuka.\n\nLokasi: {path}\n\nPenyebab: {penyebab}",
        )
        if conn is not None:
            conn.close()
        return 1

    widget = CocoWidget(conn, pengaturan_path=pengaturan.path_untuk(path))
    widget.show()
    try:
        return app.exec()
    finally:
        widget.simpan_pengaturan()  # posisi terakhir, juga sesudah berjalan-jalan
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
