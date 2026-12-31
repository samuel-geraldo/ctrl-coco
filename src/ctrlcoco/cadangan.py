"""Cadangan database otomatis: satu salinan per hari, hanya beberapa yang terbaru disimpan.

Tanpa Qt. `today` diberikan sebagai parameter supaya bisa dites tanpa menunggu hari berganti.
"""
import re
import sqlite3
from datetime import date
from pathlib import Path

NAMA_FOLDER = "cadangan"
SIMPAN_BAWAAN = 7
# Hanya file dengan pola ini yang dianggap cadangan buatan CtrlCoco; file lain tidak disentuh.
POLA = re.compile(r"^ctrlcoco-(\d{4}-\d{2}-\d{2})\.db$")


def nama_file(today: date) -> str:
    return f"ctrlcoco-{today.isoformat()}.db"


def folder_untuk(db_path: Path) -> Path:
    """Folder cadangan diletakkan di sebelah database."""
    return Path(db_path).parent / NAMA_FOLDER


def _cadangan_lama(folder: Path) -> list[Path]:
    """Cadangan buatan CtrlCoco di folder, urut dari yang terlama."""
    hasil = []
    for p in folder.iterdir():
        cocok = POLA.match(p.name)
        if not cocok:
            continue
        try:
            tanggal = date.fromisoformat(cocok.group(1))
        except ValueError:  # bentuknya mirip tapi bukan tanggal: bukan buatan kita
            continue
        hasil.append((tanggal, p))
    return [p for _, p in sorted(hasil)]


def buat_cadangan(
    conn: sqlite3.Connection, folder: Path, today: date, simpan: int = SIMPAN_BAWAAN
) -> Path | None:
    """Salin database ke `folder/ctrlcoco-YYYY-MM-DD.db`, sekali per hari.

    Mengembalikan path cadangan baru, atau None bila cadangan hari ini sudah ada.
    Setelah itu hanya `simpan` cadangan terbaru yang dipertahankan.
    """
    if simpan < 1:
        raise ValueError("simpan minimal 1")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    tujuan = folder / nama_file(today)
    if tujuan.exists():
        return None

    # backup() menyalin halaman demi halaman dengan aman walau koneksi sedang dipakai.
    # Ditulis ke file sementara dulu, supaya cadangan setengah jadi tidak tampak utuh.
    sementara = tujuan.with_suffix(".tmp")
    # backup() mencoba ulang tanpa batas bila database dikunci proses lain (#177). Kunci
    # baca diambil dulu lewat transaksi: bila tidak dapat, "database is locked" dilempar
    # setelah waktu tunggu koneksi. Selama dipegang, proses lain tidak bisa mengunci.
    conn.execute("BEGIN")
    try:
        conn.execute("SELECT COUNT(*) FROM sqlite_master").fetchone()
        salinan = sqlite3.connect(sementara)
        try:
            conn.backup(salinan)
        finally:
            salinan.close()
    finally:
        conn.rollback()
    sementara.replace(tujuan)

    for lama in _cadangan_lama(folder)[:-simpan]:
        lama.unlink()
    return tujuan
