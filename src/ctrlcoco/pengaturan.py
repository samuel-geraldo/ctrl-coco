"""Pengaturan yang diingat antar-pembukaan (#187): posisi Coco dan pilihan jalan-jalan.

Disimpan sebagai JSON kecil di samping database. Tanpa Qt. File yang hilang, rusak,
atau berisi nilai aneh tidak pernah menghentikan CtrlCoco: pengaturan bawaan dipakai.
"""
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

NAMA_FILE = "pengaturan.json"


@dataclass(frozen=True)
class Pengaturan:
    x: int | None = None  # posisi kiri-atas jendela Coco; None = posisi bawaan
    y: int | None = None
    jalan_jalan: bool = False


def path_untuk(db_path) -> Path:
    """pengaturan.json di folder yang sama dengan database."""
    return Path(db_path).with_name(NAMA_FILE)


def _bilangan_bulat(nilai) -> int | None:
    # bool adalah turunan int di Python; True tidak boleh terbaca sebagai x = 1.
    return nilai if isinstance(nilai, int) and not isinstance(nilai, bool) else None


def baca(path) -> Pengaturan:
    """Baca pengaturan; bawaan untuk file yang hilang atau rusak, per nilai yang aneh."""
    try:
        isi = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Pengaturan()
    if not isinstance(isi, dict):
        return Pengaturan()
    x, y = _bilangan_bulat(isi.get("x")), _bilangan_bulat(isi.get("y"))
    if x is None or y is None:
        x = y = None  # posisi hanya berarti bila keduanya ada
    jalan = isi.get("jalan_jalan")
    return Pengaturan(x, y, jalan if isinstance(jalan, bool) else False)


def simpan(path, pengaturan: Pengaturan) -> None:
    """Tulis pengaturan. Gagal menulis (folder hilang, izin ditolak) diabaikan.

    Ditulis ke file sementara lalu diganti sekaligus (os.replace), supaya file tidak
    pernah setengah tertulis bila CtrlCoco berhenti di tengah jalan.
    """
    path = Path(path)
    sementara = path.with_name(path.name + ".tmp")
    try:
        sementara.write_text(json.dumps(asdict(pengaturan)), encoding="utf-8")
        os.replace(sementara, path)
    except OSError:
        try:
            sementara.unlink(missing_ok=True)
        except OSError:
            pass
