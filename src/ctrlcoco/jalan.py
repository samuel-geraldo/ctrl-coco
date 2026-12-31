"""Coco jalan-jalan di atas taskbar (#185): perhitungan langkah, tanpa Qt.

Widget yang menggerakkan jendelanya; modul ini hanya menghitung posisi berikutnya dan
kapan Coco boleh berjalan, supaya bisa dites tanpa layar.
"""

LANGKAH_PX = 2  # jarak tiap langkah; kecil supaya geraknya pelan dan tidak mengganggu


def langkah_jalan(x: int, arah: int, kiri: int, kanan: int, langkah: int) -> tuple[int, int]:
    """Posisi x dan arah (1 ke kanan, -1 ke kiri) sesudah satu langkah.

    `kiri` dan `kanan` adalah batas x kiri jendela Coco. Di tepi, Coco berhenti tepat
    di batas lalu berbalik. Posisi di luar batas ditarik masuk. Bila jalurnya lebih
    sempit dari Coco (kanan < kiri), Coco diam di kiri.
    """
    if kanan < kiri:
        return kiri, 1
    x = min(max(x, kiri), kanan) + arah * langkah
    if x >= kanan:
        return kanan, -1
    if x <= kiri:
        return kiri, 1
    return x, arah


def boleh_jalan(mood: str | None, merayakan: bool, bereaksi: bool, diseret: bool) -> bool:
    """Coco hanya berjalan saat senang, dan tidak saat merayakan, bereaksi, atau diseret.

    Saat waspada atau tidur Coco diam, supaya gelembungnya mudah dibaca.
    """
    return mood == "senang" and not (merayakan or bereaksi or diseret)
