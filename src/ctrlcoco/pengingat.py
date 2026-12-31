"""Kapan notifikasi deadline dikirim (#155). Tanpa Qt; `now` selalu parameter.

Gelembung Coco sudah menampilkan sisa waktu, tapi bisa tertutup jendela lain. Notifikasi
Windows dikirim sekali per task saat deadline-nya tinggal BATAS_MENIT menit atau kurang.
"""
from datetime import datetime, timedelta

from ctrlcoco.data import TIME_FORMAT
from ctrlcoco.pesan import _potong_judul, teks_sisa_waktu

BATAS_MENIT = 60
# Teks notifikasi Windows dibatasi 255 karakter; tiga baris (judul dipotong) pasti muat.
MAKS_BARIS = 3


class Pengingat:
    """Mengingat task mana yang sudah diberi notifikasi selama aplikasi berjalan."""

    def __init__(self) -> None:
        # Kunci (id, deadline): deadline yang diubah lewat Ubah task boleh diingatkan lagi.
        self._sudah: set[tuple[int, str]] = set()

    def periksa(self, task, now: datetime) -> str | None:
        """Teks notifikasi untuk satu task, atau None bila tidak perlu."""
        if task is None or task["deadline"] is None:
            return None
        deadline = datetime.strptime(task["deadline"], TIME_FORMAT)
        sisa = deadline - now
        # Di bawah 1 menit atau sudah lewat: gelembung Coco yang menyampaikannya.
        if not timedelta(minutes=1) <= sisa <= timedelta(minutes=BATAS_MENIT):
            return None
        kunci = (task["id"], task["deadline"])
        if kunci in self._sudah:
            return None
        self._sudah.add(kunci)
        judul = _potong_judul(task["title"])
        return f"{judul}: deadline {teks_sisa_waktu(deadline, now)}."

    def periksa_semua(self, tasks, now: datetime) -> str | None:
        """Satu teks untuk semua task yang perlu diingatkan sekarang, atau None (#175).

        Semua task diperiksa, bukan hanya yang terdekat: task telat selalu paling awal dan
        akan menghalangi yang lain. Digabung, karena notifikasi yang dikirim beruntun bisa
        saling menimpa.
        """
        baris = [teks for t in tasks if (teks := self.periksa(t, now)) is not None]
        if not baris:
            return None
        lebih = len(baris) - MAKS_BARIS
        if lebih > 0:
            baris = baris[:MAKS_BARIS] + [f"dan {lebih} task lain."]
        return "\n".join(baris)
