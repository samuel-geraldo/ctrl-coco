r"""Buat gambar README (PNG) tanpa membuka widget sungguhan.

Pakai (dari akar repo):
    $env:PYTHONPATH = "src"
    python scripts/seed_demo.py              # sekali saja, mengisi demo.db
    python scripts/tangkapan_layar.py        # menulis PNG ke docs/gambar/

Yang dihasilkan:
    widget_senang.png, widget_waspada.png, widget_tidur.png   Coco di tiga kondisi
    widget_lompat.png                                         Coco merayakan streak 7 hari
    ringkasan.png                                             jendela Ringkasan
    tinjauan.png                                              jendela Tinjauan mingguan
    form_ubah_task.png                                        form Ubah task
    cari.png                                                  jendela Cari

Tiap kondisi Coco dirender dari database sementara kecil dengan waktu tetap, jadi
kondisinya ditentukan get_mood yang sungguhan, bukan diatur langsung. Jendela Ringkasan,
Tinjauan mingguan, form Ubah task, dan jendela Cari dirender dari demo.db. Database
harian tidak pernah dibaca: path itu ditolak.
"""
import argparse
import os
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

# Qt menggambar di memori saja, tanpa jendela di layar. Harus diatur sebelum Qt dimuat.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from ctrlcoco import data, db  # noqa: E402
from ctrlcoco.form_ubah_task import FormUbahTask  # noqa: E402
from ctrlcoco.jendela_cari import JendelaCari  # noqa: E402
from ctrlcoco.mood import MOODS, get_mood  # noqa: E402
from ctrlcoco.pesan import pesan_perayaan  # noqa: E402
from ctrlcoco.ringkasan import JendelaRingkasan  # noqa: E402
from ctrlcoco.tinjauan import JendelaTinjauan  # noqa: E402
from ctrlcoco.widget import DURASI_PERAYAAN_MS, CocoWidget  # noqa: E402

# Waktu tetap untuk ketiga kondisi, supaya gambar yang sama bisa dibuat ulang kapan saja.
WAKTU_TETAP = datetime(2026, 11, 14, 9, 0)
# Kata contoh untuk gambar jendela Cari; ada di judul task demo.
KATA_CARI = "laporan"
# Jam tetap untuk Tinjauan mingguan: tengah hari, jadi task berdeadline hari ini belum terlambat.
JAM_TINJAUAN = time(12, 0)
# Tonggak streak yang dirayakan Coco di gambar lompat.
TONGGAK_LOMPAT = 7
FOLDER_GAMBAR = Path(__file__).resolve().parents[1] / "docs" / "gambar"


def demo_db_path() -> Path:
    return db.default_db_path().with_name("demo.db")


def buat_db_kondisi(kondisi: str, now: datetime = WAKTU_TETAP):
    """Database di memori yang membuat get_mood(conn, now) mengembalikan `kondisi`."""
    conn = db.connect(":memory:")
    db.init_db(conn)
    if kondisi == "waspada":
        # Deadline 2 jam lagi: kurang dari 24 jam.
        area_id = data.add_area(conn, "Kuliah")
        deadline = (now + timedelta(hours=2)).strftime(data.TIME_FORMAT)
        data.add_task(conn, area_id, "Laporan praktikum", deadline, now=now)
    elif kondisi == "senang":
        # Log hari ini dengan kedua kotak dicentang, tanpa deadline dekat.
        data.set_daily_log(conn, now.date().isoformat(), True, True)
    elif kondisi != "tidur":
        # "tidur": tanpa log hari ini dan tanpa deadline dekat, jadi database dibiarkan kosong.
        conn.close()
        raise ValueError(f"Kondisi tidak dikenal: {kondisi}")
    return conn


def buat_db_tonggak(hari: int, now: datetime = WAKTU_TETAP):
    """Database di memori dengan log valid `hari` hari berturut-turut sampai hari ini."""
    conn = db.connect(":memory:")
    db.init_db(conn)
    for mundur in range(hari):
        tanggal = now.date() - timedelta(days=mundur)
        data.set_daily_log(conn, tanggal.isoformat(), True, True)
    return conn


def buat_widget_lompat(conn, now: datetime = WAKTU_TETAP) -> CocoWidget:
    """Widget yang sedang merayakan tonggak streak, berhenti di puncak lompatan."""
    widget = CocoWidget(conn)
    widget.refresh(now)
    widget.mulai_perayaan(pesan_perayaan(TONGGAK_LOMPAT), DURASI_PERAYAAN_MS["tonggak"])
    widget.next_frame()  # frame 1 ancang-ancang, frame 2 puncak lompatan
    return widget


def simpan(widget, tujuan: Path) -> None:
    # grab() menggambar widget ke gambar di memori; latar tembus pandang tetap tembus pandang.
    if not widget.grab().save(str(tujuan)):
        raise OSError(f"Gagal menulis {tujuan}")


def render_widget(kondisi: str, folder: Path, now: datetime = WAKTU_TETAP) -> Path:
    conn = buat_db_kondisi(kondisi, now)
    try:
        # Pastikan get_mood benar-benar menghasilkan kondisi yang dimaksud.
        hasil = get_mood(conn, now)
        if hasil != kondisi:
            raise RuntimeError(f"get_mood mengembalikan {hasil!r}, bukan {kondisi!r}")
        widget = CocoWidget(conn)
        widget.refresh(now)
        widget.adjustSize()
        tujuan = folder / f"widget_{kondisi}.png"
        simpan(widget, tujuan)
        widget.deleteLater()
    finally:
        conn.close()
    return tujuan


def render_widget_lompat(folder: Path, now: datetime = WAKTU_TETAP) -> Path:
    conn = buat_db_tonggak(TONGGAK_LOMPAT, now)
    try:
        widget = buat_widget_lompat(conn, now)
        tujuan = folder / "widget_lompat.png"
        simpan(widget, tujuan)
        widget.deleteLater()
    finally:
        conn.close()
    return tujuan


def render_ringkasan(db_path: Path, folder: Path, today: date) -> Path:
    conn = db.connect(db_path)
    try:
        jendela = JendelaRingkasan(conn, today=today)
        jendela.adjustSize()
        tujuan = folder / "ringkasan.png"
        simpan(jendela, tujuan)
        jendela.deleteLater()
    finally:
        conn.close()
    return tujuan


def buat_jendela_tinjauan(db_path: Path, today: date) -> JendelaTinjauan:
    """Jendela Tinjauan mingguan dari demo.db; angkanya dibaca sekali saat jendela dibuat."""
    conn = db.connect(db_path)
    try:
        jendela = JendelaTinjauan(conn, now=datetime.combine(today, JAM_TINJAUAN))
    finally:
        conn.close()
    jendela.adjustSize()
    return jendela


def render_tinjauan(db_path: Path, folder: Path, today: date) -> Path:
    jendela = buat_jendela_tinjauan(db_path, today)
    tujuan = folder / "tinjauan.png"
    simpan(jendela, tujuan)
    jendela.deleteLater()
    return tujuan


def buat_form_ubah_task(db_path: Path) -> FormUbahTask:
    """Form Ubah task dari demo.db; daftar task dibaca sekali saat form dibuat."""
    conn = db.connect(db_path)
    try:
        form = FormUbahTask(conn, jam=lambda: WAKTU_TETAP)
    finally:
        conn.close()
    form.adjustSize()
    return form


def render_form_ubah_task(db_path: Path, folder: Path) -> Path:
    form = buat_form_ubah_task(db_path)
    tujuan = folder / "form_ubah_task.png"
    simpan(form, tujuan)
    form.deleteLater()
    return tujuan


def buat_jendela_cari(db_path: Path) -> JendelaCari:
    """Jendela Cari dari demo.db dengan KATA_CARI; hasil dibaca sekali saat kata diisi."""
    conn = db.connect(db_path)
    try:
        jendela = JendelaCari(conn)
        jendela.kata_edit.setText(KATA_CARI)
    finally:
        conn.close()
    jendela.resize(520, 170)  # cukup untuk beberapa hasil, tanpa ruang kosong besar
    return jendela


def render_cari(db_path: Path, folder: Path) -> Path:
    jendela = buat_jendela_cari(db_path)
    tujuan = folder / "cari.png"
    simpan(jendela, tujuan)
    jendela.deleteLater()
    return tujuan


def render_semua(db_path: Path, folder: Path, today: date) -> list[Path]:
    # QApplication dibuat lebih dulu; bila sudah ada (misalnya saat tes), pakai yang itu.
    app = QApplication.instance() or QApplication(sys.argv[:1])
    folder.mkdir(parents=True, exist_ok=True)
    hasil = [render_widget(kondisi, folder) for kondisi in MOODS]
    hasil.append(render_widget_lompat(folder))
    hasil.append(render_ringkasan(db_path, folder, today))
    hasil.append(render_tinjauan(db_path, folder, today))
    hasil.append(render_form_ubah_task(db_path, folder))
    hasil.append(render_cari(db_path, folder))
    app.processEvents()
    return hasil


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--db", help="path demo.db (bawaan: demo.db di folder AppData)")
    parser.add_argument("--out", help="folder tujuan PNG (bawaan: docs/gambar)")
    args = parser.parse_args(argv)

    sumber = Path(args.db) if args.db else demo_db_path()
    # Ditolak sebelum database dibuka sama sekali.
    if sumber.resolve() == db.default_db_path().resolve():
        print(f"{sumber} adalah database harian Anda. Pakai demo.db (python scripts/seed_demo.py).")
        return 1
    if not sumber.is_file():
        # connect() akan membuat berkas kosong bila path belum ada, jadi diperiksa dulu.
        print(f"{sumber} tidak ada. Jalankan python scripts/seed_demo.py dulu.")
        return 1

    folder = Path(args.out) if args.out else FOLDER_GAMBAR
    for berkas in render_semua(sumber, folder, date.today()):
        print(f"Ditulis: {berkas}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
