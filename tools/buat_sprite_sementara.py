"""Membuat sprite SEMENTARA Coco (senang, waspada, tidur, lompat) ke assets/sprites/.

Digambar dari bentuk sederhana dengan warna palet docs/sprite.md, tanpa aset luar, sampai
pixel art asli dari Piskel selesai (#71-#73; lompat #146). Hasilnya selalu sama setiap dijalankan.

Dari akar repo:
    pip install -r requirements-tools.txt
    python tools/buat_sprite_sementara.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

FOLDER_SPRITE = Path(__file__).resolve().parents[1] / "assets" / "sprites"
UKURAN = 64

# Palet dari docs/sprite.md.
GARIS = "#4a3220"
HITAM = "#2a1a10"
TELINGA = "#8a5a20"
BAYANG = "#b97d2e"
BADAN = "#d1923a"
KEPALA = "#e3a448"
DADA = "#f3dcaa"
MONCONG = "#faebc6"
KUNING = "#ffd23f"
ABU = "#7b8794"
PUTIH = "#dfe6ee"


def kanvas():
    gambar = Image.new("RGBA", (UKURAN, UKURAN), (0, 0, 0, 0))
    return gambar, ImageDraw.Draw(gambar)


def oval(draw, kotak, warna):
    draw.ellipse(kotak, fill=warna, outline=GARIS)


def kalung(draw, x0, x1, y):
    draw.rectangle((x0, y, x1, y + 3), fill=PUTIH, outline=GARIS)
    for x in range(x0 + 3, x1 - 1, 5):
        draw.rectangle((x, y + 1, x + 1, y + 2), fill=ABU)
    tengah = (x0 + x1) // 2
    oval(draw, (tengah - 3, y + 3, tengah + 3, y + 9), KUNING)


def hidung(draw, x, y):
    """Hidung dengan pojok kiri atas di (x, y)."""
    draw.ellipse((x, y, x + 6, y + 4), fill=HITAM)
    draw.point((x + 2, y + 1), fill=ABU)


def duduk(draw, ujung_ekor):
    """Badan Coco duduk menghadap depan; ekor berpangkal di kanan bawah."""
    pangkal = (42, 54)
    draw.line((pangkal, ujung_ekor), fill=GARIS, width=7)
    draw.line((pangkal, ujung_ekor), fill=BAYANG, width=5)
    x, y = ujung_ekor
    oval(draw, (x - 3, y - 3, x + 3, y + 3), DADA)
    oval(draw, (18, 33, 46, 61), BADAN)
    draw.ellipse((25, 37, 39, 55), fill=DADA)
    oval(draw, (20, 54, 30, 62), KEPALA)
    oval(draw, (34, 54, 44, 62), KEPALA)
    for x in (23, 27, 37, 41):
        draw.line((x, 59, x, 61), fill=GARIS)


def kepala(draw, x, y):
    """Kepala Coco, sama persis di semua pose; (x, y) = pojok kiri atas tengkoraknya.

    Hanya mata dan mulut yang berbeda antarpose, digambar pemanggilnya sesudah ini.
    """
    oval(draw, (x, y, x + 28, y + 26), KEPALA)
    # Telinga menggantung di kedua sisi, menutupi tepi kepala.
    oval(draw, (x - 2, y + 5, x + 7, y + 23), TELINGA)
    oval(draw, (x + 21, y + 5, x + 30, y + 23), TELINGA)
    oval(draw, (x + 5, y + 14, x + 23, y + 27), MONCONG)
    hidung(draw, x + 11, y + 15)


def coco_duduk(ujung_ekor, turun=0):
    """Kanvas berisi Coco duduk tanpa mata dan mulut, serta letak kepalanya.

    `turun` = berapa piksel kepala merunduk (dipakai ancang-ancang lompat).
    """
    gambar, draw = kanvas()
    duduk(draw, ujung_ekor)
    kalung(draw, 22, 42, 37 + turun)
    x, y = 18, 11 + turun
    kepala(draw, x, y)
    return gambar, draw, x, y


def senang(ujung_ekor, turun=0):
    gambar, draw, x, y = coco_duduk(ujung_ekor, turun)
    for mata in (x + 8, x + 17):
        draw.ellipse((mata, y + 8, mata + 3, y + 12), fill=HITAM)
        draw.point((mata + 1, y + 9), fill=PUTIH)
    # Mulut terbuka tersenyum dengan lidah.
    draw.line((x + 14, y + 19, x + 14, y + 21), fill=GARIS)
    draw.polygon(
        [(x + 9, y + 21), (x + 19, y + 21), (x + 17, y + 24), (x + 11, y + 24)], fill=HITAM
    )
    draw.rectangle((x + 12, y + 23, x + 16, y + 27), fill=BAYANG, outline=GARIS)
    return gambar


def waspada(tanda_seru):
    gambar, draw, x, y = coco_duduk((56, 40))
    # Mata membesar dan alis terangkat; bentuk kepala dan telinganya tetap.
    for mata in (x + 8, x + 16):
        draw.ellipse((mata, y + 7, mata + 4, y + 13), fill=HITAM)
        draw.rectangle((mata + 1, y + 8, mata + 2, y + 9), fill=PUTIH)
    draw.line((x + 8, y + 5, x + 11, y + 3), fill=GARIS)
    draw.line((x + 17, y + 3, x + 20, y + 5), fill=GARIS)
    # Mulut kecil membulat.
    draw.line((x + 14, y + 19, x + 14, y + 20), fill=GARIS)
    draw.ellipse((x + 12, y + 21, x + 16, y + 24), fill=HITAM)
    if tanda_seru:
        draw.rectangle((57, 4, 61, 16), fill=KUNING, outline=GARIS)
        draw.rectangle((57, 19, 61, 23), fill=KUNING, outline=GARIS)
    return gambar


def tidur(napas_badan, napas_kepala, huruf_z):
    """Coco berbaring. `napas_*` = berapa piksel badan dan kepala terangkat."""
    gambar, draw = kanvas()
    oval(draw, (48, 51, 62, 60), BAYANG)  # ekor melingkar
    oval(draw, (57, 53, 63, 59), DADA)  # ujung ekor krem, sama seperti saat duduk
    oval(draw, (20, 36 - napas_badan, 59, 61), BADAN)
    oval(draw, (38, 45 - napas_badan, 56, 61), BAYANG)  # paha belakang
    y = -napas_kepala
    kepala(draw, 6, 31 + y)
    # Mata tertutup: garis lengkung.
    for x in (14, 22):
        draw.point([(x, 41 + y), (x + 4, 41 + y)], fill=HITAM)
        draw.line((x + 1, 42 + y, x + 3, 42 + y), fill=HITAM)
    oval(draw, (8, 55, 20, 62), KEPALA)  # kaki depan menopang dagu
    oval(draw, (22, 55, 34, 62), KEPALA)
    for x, atas, lebar in huruf_z:
        titik = [(x, atas), (x + lebar, atas), (x, atas + lebar), (x + lebar, atas + lebar)]
        draw.line(titik, fill=ABU, width=2)
    return gambar


def bintang(draw, x, y):
    """Kilau kecil berbentuk plus, tanda Coco sedang merayakan."""
    draw.rectangle((x - 1, y - 3, x + 1, y + 3), fill=KUNING)
    draw.rectangle((x - 3, y - 1, x + 3, y + 1), fill=KUNING)


def lompat(naik, ujung_ekor, kilau):
    """Coco senang yang melompat. `naik` = berapa piksel badan terangkat dari lantai.

    Nilai negatif berarti ancang-ancang: kepala merunduk, kaki tetap di lantai.
    """
    sosok = senang(ujung_ekor, turun=max(0, -naik))
    gambar, draw = kanvas()
    if naik > 0:
        # Bayangan di lantai mengecil saat Coco makin tinggi; sosok menutupi bagian atasnya.
        lebar = 12 - naik // 2
        draw.ellipse((32 - lebar, 60, 32 + lebar, 63), fill=BAYANG)
        # Geser ke atas: baris kosong di atas kepala dibuang.
        gambar.alpha_composite(sosok.crop((0, naik, UKURAN, UKURAN)), (0, 0))
    else:
        gambar.alpha_composite(sosok)
    for x, y in kilau:
        bintang(draw, x, y)
    return gambar


def semua_frame():
    """Frame tiap kondisi, urut menurut nomor berkasnya."""
    z_kecil = (40, 24, 4)
    z_besar = (49, 11, 7)
    return {
        # Ekor naik, tengah, turun, tengah.
        "senang": [senang(ujung) for ujung in ((54, 36), (58, 44), (59, 53), (58, 44))],
        # Tanda seru berkedip.
        "waspada": [waspada(True), waspada(False)],
        # Empat frame x 500 ms = satu tarikan dan embusan napas tiap 2 detik.
        "tidur": [
            tidur(0, 0, []),
            tidur(1, 0, [z_kecil]),
            tidur(2, 1, [z_kecil, z_besar]),
            tidur(1, 0, [z_besar]),
        ],
        # Ancang-ancang, melayang dengan kilau, mendarat. 3 frame x 200 ms = satu lompatan.
        "lompat": [
            lompat(-4, (56, 46), []),
            lompat(8, (57, 30), [(7, 10), (57, 8)]),
            lompat(3, (58, 40), [(5, 20)]),
        ],
    }


def main(folder: Path = FOLDER_SPRITE) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    hasil = []
    for kondisi, frames in semua_frame().items():
        for n, gambar in enumerate(frames, start=1):
            path = folder / f"{kondisi}_{n}.png"
            gambar.save(path)
            hasil.append(path)
    return hasil


if __name__ == "__main__":
    for path in main():
        print(path)
