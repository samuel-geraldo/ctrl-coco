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
GARIS = "#2a1a10"
TELINGA_GELAP = "#76491a"
TELINGA = "#8a5a20"
TELINGA_TERANG = "#a8702a"
BAYANG = "#b97d2e"
BADAN = "#d1923a"
KEPALA = "#e3a448"
TERANG = "#f4c26c"
DADA = "#f3dcaa"
MONCONG = "#faebc6"
EMAS = "#ffb703"
KUNING = "#ffd23f"
ABU = "#7b8794"
PUTIH = "#dfe6ee"
PIPI = "#e8876a"
MERAH = "#c8403a"


def kanvas():
    gambar = Image.new("RGBA", (UKURAN, UKURAN), (0, 0, 0, 0))
    return gambar, ImageDraw.Draw(gambar)


def oval(draw, kotak, warna):
    draw.ellipse(kotak, fill=warna, outline=GARIS)


def bulat(gambar, kotak, terang, warna, gelap, tebal=2):
    """Oval bergaris gelap yang tampak bulat: terang di kiri atas, gelap di kanan bawah."""
    topeng = Image.new("1", gambar.size)
    ImageDraw.Draw(topeng).ellipse(kotak, fill=1)
    isi = Image.new("RGBA", gambar.size, gelap)
    draw = ImageDraw.Draw(isi)
    x0, y0, x1, y1 = kotak
    draw.ellipse((x0 - tebal, y0 - tebal, x1 - tebal, y1 - tebal), fill=terang)
    draw.ellipse((x0 + 1, y0 + tebal, x1 - tebal, y1 - tebal), fill=warna)
    gambar.paste(isi, (0, 0), topeng)
    ImageDraw.Draw(gambar).ellipse(kotak, outline=GARIS)


def kaki(gambar, x, y):
    """Kaki mungil dengan pojok kiri atas di (x, y)."""
    bulat(gambar, (x, y, x + 10, y + 7), TERANG, KEPALA, BADAN, tebal=1)


def ekor(gambar, pangkal, ujung):
    draw = ImageDraw.Draw(gambar)
    x, y = pangkal
    oval(draw, (x - 3, y - 3, x + 3, y + 3), BADAN)  # pangkal membulat
    draw.line((pangkal, ujung), fill=GARIS, width=7)
    draw.line((pangkal, ujung), fill=BADAN, width=5)
    x, y = ujung
    oval(draw, (x - 4, y - 4, x + 4, y + 4), DADA)


def kepala(gambar, x, y):
    """Kepala Coco, sama persis di semua pose; (x, y) = pojok kiri atas tengkoraknya.

    Hanya mata dan mulut yang berbeda antarpose, digambar pemanggilnya sesudah ini.
    """
    draw = ImageDraw.Draw(gambar)
    bulat(gambar, (x, y, x + 36, y + 30), TERANG, KEPALA, BADAN)
    # Telinga menggantung di kedua sisi, menutupi tepi kepala.
    for kiri in (x - 6, x + 32):
        bulat(
            gambar, (kiri, y + 5, kiri + 10, y + 26), TELINGA_TERANG, TELINGA, TELINGA_GELAP
        )
    # Moncong tanpa garis tepi, supaya wajahnya lembut.
    draw.ellipse((x + 10, y + 16, x + 26, y + 28), fill=MONCONG)
    draw.ellipse((x + 15, y + 16, x + 21, y + 19), fill=GARIS)
    draw.point((x + 17, y + 17), fill=ABU)
    for pipi in (x + 6, x + 27):
        draw.rectangle((pipi, y + 19, pipi + 3, y + 20), fill=PIPI)


def mata_batang(draw, x, y, atas=9, bawah=16):
    for mata in (x + 10, x + 24):
        draw.rectangle((mata, y + atas, mata + 2, y + bawah), fill=GARIS)
        draw.point((mata, y + atas), fill=PUTIH)


def mata_lengkung(draw, x, y, atas, bawah):
    """Mata terpejam: ujung lengkungnya di `atas`, tengahnya di `bawah`."""
    for mata in (x + 7, x + 24):
        arah = 1 if bawah > atas else -1
        draw.rectangle((mata, y + atas - 1, mata + 1, y + atas), fill=GARIS)
        draw.rectangle((mata + 4, y + atas - 1, mata + 5, y + atas), fill=GARIS)
        draw.rectangle((mata + 1, y + bawah + arah - 1, mata + 4, y + bawah + arah), fill=GARIS)


def mulut_senyum(draw, x, y):
    draw.rectangle((x + 14, y + 22, x + 22, y + 23), fill=GARIS)
    draw.rectangle((x + 15, y + 24, x + 21, y + 25), fill=GARIS)
    draw.rectangle((x + 16, y + 26, x + 20, y + 26), fill=GARIS)
    draw.rectangle((x + 17, y + 24, x + 19, y + 25), fill=PIPI)


def liontin(gambar, x, y):
    """Liontin emas dengan pojok kiri atas di (x, y)."""
    bulat(gambar, (x, y, x + 8, y + 8), KUNING, KUNING, EMAS)


def coco_duduk(ujung_ekor, turun=0, tangan=46):
    """Kanvas berisi Coco duduk tanpa mata dan mulut, serta letak kepalanya.

    `turun` = berapa piksel kepala merunduk (dipakai ancang-ancang lompat).
    `tangan` = tinggi kaki depan; angka lebih kecil berarti terangkat.
    """
    gambar, draw = kanvas()
    ekor(gambar, (40, 54), ujung_ekor)
    bulat(gambar, (20, 34, 44, 61), TERANG, BADAN, BAYANG)
    draw.ellipse((26, 38, 38, 57), fill=DADA)
    kaki(gambar, 19, 55)
    kaki(gambar, 35, 55)
    kaki(gambar, 14, tangan)
    kaki(gambar, 40, tangan)
    # Kalung perak dengan liontin emas, tepat di bawah dagu.
    atas = 39 + turun
    draw.rectangle((22, atas, 42, atas + 3), fill=PUTIH, outline=GARIS)
    for x in range(25, 41, 4):
        draw.line((x, atas + 1, x, atas + 2), fill=ABU)
    liontin(gambar, 28, atas + 2)
    x, y = 14, 9 + turun
    kepala(gambar, x, y)
    return gambar, draw, x, y


def senang(ujung_ekor):
    gambar, draw, x, y = coco_duduk(ujung_ekor)
    mata_batang(draw, x, y)
    mulut_senyum(draw, x, y)
    return gambar


def gelembung_seru(gambar):
    """Gelembung kecil berisi tanda seru di kanan atas."""
    draw = ImageDraw.Draw(gambar)
    draw.ellipse((47, 0, 63, 12), fill=MONCONG, outline=GARIS)
    # Ekor gelembung berhenti di atas telinga.
    draw.polygon([(48, 9), (52, 11), (47, 13)], fill=MONCONG)
    draw.line((48, 9, 47, 13), fill=GARIS)
    draw.line((47, 13, 52, 12), fill=GARIS)
    draw.rectangle((54, 2, 56, 7), fill=MERAH)
    draw.rectangle((54, 9, 56, 10), fill=MERAH)


def waspada(kaget):
    """`kaget` = garis kejut di kiri-kanan badan; berkedip antarframe."""
    gambar, draw, x, y = coco_duduk((55, 46))
    mata_batang(draw, x, y)
    # Alis terangkat dan mulut kecil membulat.
    draw.line((x + 8, y + 6, x + 11, y + 4), fill=GARIS)
    draw.line((x + 25, y + 4, x + 28, y + 6), fill=GARIS)
    draw.rectangle((x + 16, y + 22, x + 20, y + 25), fill=GARIS)
    draw.rectangle((x + 17, y + 23, x + 19, y + 24), fill=PIPI)
    gelembung_seru(gambar)
    if kaget:
        for x, y in ((9, 40), (7, 39), (5, 38), (9, 46), (7, 47), (5, 48)):
            draw.rectangle((x, y, x + 1, y + 1), fill=MERAH)
    return gambar


def tidur(napas_badan, napas_kepala, huruf_z):
    """Coco berbaring. `napas_*` = berapa piksel badan dan kepala terangkat."""
    gambar, draw = kanvas()
    bulat(gambar, (22, 31 - napas_badan, 61, 61), TERANG, BADAN, BAYANG)
    # Ekor melingkar ke depan, dengan ujung krem.
    ekor(gambar, (59, 58), (51, 58))
    x, y = 7, 29 - napas_kepala
    kepala(gambar, x, y)
    mata_lengkung(draw, x, y, 13, 14)
    draw.line((x + 17, y + 23, x + 19, y + 23), fill=GARIS)
    liontin(gambar, 21, 54)  # menyembul di bawah dagu
    kaki(gambar, 10, 55)  # kaki depan menopang dagu
    kaki(gambar, 30, 55)
    for x, atas, lebar in huruf_z:
        titik = [(x, atas), (x + lebar, atas), (x, atas + lebar), (x + lebar, atas + lebar)]
        draw.line(titik, fill=ABU, width=2)
    return gambar


def bintang(draw, x, y):
    """Kilau kecil berbentuk plus, tanda Coco sedang merayakan."""
    draw.rectangle((x - 1, y - 3, x + 1, y + 3), fill=KUNING)
    draw.rectangle((x - 3, y - 1, x + 3, y + 1), fill=KUNING)


def lompat(naik, ujung_ekor, kilau):
    """Coco tertawa sambil melompat. `naik` = berapa piksel badan terangkat dari lantai.

    Nilai negatif berarti ancang-ancang: kepala merunduk, kaki tetap di lantai.
    """
    sosok, draw, x, y = coco_duduk(ujung_ekor, turun=max(0, -naik), tangan=38 if naik > 0 else 46)
    mata_lengkung(draw, x, y, 14, 13)
    mulut_senyum(draw, x, y)
    gambar, draw = kanvas()
    if naik > 0:
        # Bayangan di lantai mengecil saat Coco makin tinggi.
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
    z_kecil = (43, 20, 4)
    z_besar = (52, 7, 7)
    return {
        # Ekor naik, tengah, turun, tengah.
        "senang": [senang(ujung) for ujung in ((54, 42), (57, 48), (58, 55), (57, 48))],
        # Garis kejut berkedip.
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
            lompat(-4, (56, 50), []),
            lompat(8, (57, 42), [(5, 5), (58, 4)]),
            lompat(3, (57, 47), [(4, 8)]),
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
