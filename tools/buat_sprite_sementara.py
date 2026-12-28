"""Membuat sprite SEMENTARA Coco (senang, waspada, tidur, lompat) ke assets/sprites/.

Digambar dari bentuk sederhana dengan warna palet docs/sprite.md, tanpa aset luar, sampai
pixel art asli dari Piskel selesai (#71-#73; lompat #146). Hasilnya selalu sama setiap dijalankan.

Dari akar repo:
    pip install -r requirements-tools.txt
    python tools/buat_sprite_sementara.py
"""
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw

FOLDER_SPRITE = Path(__file__).resolve().parents[1] / "assets" / "sprites"
UKURAN = 64

# Palet dari docs/sprite.md.
GARIS = "#2a1a10"
BAYANG = "#b97d2e"
BADAN = "#d1923a"
MONCONG = "#faebc6"
KUNING = "#ffd23f"
ABU = "#7b8794"
PUTIH = "#dfe6ee"
PIPI = "#e8876a"
PIPI_LEMBUT = "#e6965a"
MERAH = "#c8403a"

# Tingkat warna untuk gradasi, dari gelap ke terang.
BULU = ("#a8702a", "#b97d2e", "#c58834", "#d1923a", "#da9b41", "#e3a448", "#ebb35a", "#f4c26c")
BULU_BADAN = BULU[:-1]
BULU_TELINGA = ("#633c18", "#76491a", "#8a5a20", "#996525", "#a8702a", "#b97d2e")
KREM = ("#e3c88e", "#ebd29c", "#f3dcaa", "#f7e4b8", "#faebc6")
EMAS = ("#e09a10", "#ffb703", "#ffd23f", "#fff3b0")

# Pola Bayer 4x4: titik selang-seling yang menghaluskan peralihan antartingkat warna.
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def kanvas():
    gambar = Image.new("RGBA", (UKURAN, UKURAN), (0, 0, 0, 0))
    return gambar, ImageDraw.Draw(gambar)


def oval(draw, kotak, warna):
    draw.ellipse(kotak, fill=warna, outline=GARIS)


def bulat(gambar, kotak, warna, garis=True, titik=0.7):
    """Oval bergradasi seperti bola, dengan cahaya dari kiri atas.

    `warna` = tingkat warna dari gelap ke terang; `titik` = kuatnya pola titik di peralihan.
    Pola dihitung dari pojok oval, jadi teksturnya ikut bergerak bersama bagian tubuhnya.
    """
    topeng = Image.new("1", gambar.size)
    ImageDraw.Draw(topeng).ellipse(kotak, fill=1)
    x0, y0, x1, y1 = kotak
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if not topeng.getpixel((x, y)):
                continue
            nx = (2 * x - x0 - x1) / (x1 - x0)
            ny = (2 * y - y0 - y1) / (y1 - y0)
            nz = max(0, 1 - nx * nx - ny * ny) ** 0.5
            terang = (0.45 - 0.4 * nx - 0.6 * ny + 0.55 * nz) / 1.35
            geser = (BAYER[(y - y0) % 4][(x - x0) % 4] / 15 - 0.5) * titik
            tingkat = round(terang * (len(warna) - 1) + geser)
            tingkat = min(max(tingkat, 0), len(warna) - 1)
            gambar.putpixel((x, y), ImageColor.getrgb(warna[tingkat]) + (255,))
    if garis:
        ImageDraw.Draw(gambar).ellipse(kotak, outline=GARIS)


def ubah_tingkat(gambar, titik, geser):
    """Buat piksel `titik` lebih gelap (geser negatif) atau lebih terang; warna lain dibiarkan."""
    for x, y in titik:
        r, g, b, _ = gambar.getpixel((x, y))
        for warna in (BULU, KREM):
            kode = f"#{r:02x}{g:02x}{b:02x}"
            if kode in warna:
                tingkat = min(max(warna.index(kode) + geser, 0), len(warna) - 1)
                gambar.putpixel((x, y), ImageColor.getrgb(warna[tingkat]) + (255,))
                break


def helai(gambar, x, y, daftar, geser):
    """Helai bulu pendek: garis miring 3 piksel mulai dari tiap titik di `daftar`."""
    for dx, dy in daftar:
        arah = 1 if dx % 2 else 0
        titik = [(x + dx, y + dy), (x + dx, y + dy + 1), (x + dx + arah, y + dy + 2)]
        ubah_tingkat(gambar, titik, geser)


def kaki(gambar, x, y):
    """Kaki mungil dengan pojok kiri atas di (x, y)."""
    bulat(gambar, (x, y, x + 10, y + 7), BULU[2:], titik=0.4)
    # Sela jari.
    ubah_tingkat(gambar, [(x + 4, y + 5), (x + 4, y + 6), (x + 7, y + 5), (x + 7, y + 6)], -2)


def ekor(gambar, pangkal, ujung):
    draw = ImageDraw.Draw(gambar)
    x, y = pangkal
    oval(draw, (x - 3, y - 3, x + 3, y + 3), BADAN)  # pangkal membulat
    draw.line((pangkal, ujung), fill=GARIS, width=7)
    # Tiga garis bertumpuk: gelap di bawah, terang di atas.
    (x0, y0), (x1, y1) = pangkal, ujung
    draw.line((pangkal, ujung), fill=BULU[2], width=5)
    draw.line((x0, y0 - 1, x1, y1 - 1), fill=BULU[4], width=3)
    draw.line((x0, y0 - 2, x1, y1 - 2), fill=BULU[6])
    bulat(gambar, (x1 - 4, y1 - 4, x1 + 4, y1 + 4), KREM)


def kepala(gambar, x, y):
    """Kepala Coco, sama persis di semua pose; (x, y) = pojok kiri atas tengkoraknya.

    Hanya mata dan mulut yang berbeda antarpose, digambar pemanggilnya sesudah ini.
    """
    draw = ImageDraw.Draw(gambar)
    bulat(gambar, (x, y, x + 36, y + 30), BULU)
    # Helai bulu di dahi dan pelipis.
    helai(gambar, x, y, [(13, 3), (17, 2), (20, 4), (24, 3), (16, 7), (21, 8)], -1)
    helai(gambar, x, y, [(9, 5), (28, 7), (7, 23), (29, 23), (31, 16)], -1)
    helai(gambar, x, y, [(15, 4), (19, 6), (11, 7), (26, 5), (6, 14)], 1)
    # Telinga menggantung di kedua sisi, dengan bayangannya di kepala.
    ubah_tingkat(gambar, [(x + 5, y + n) for n in range(8, 24)], -2)
    ubah_tingkat(gambar, [(x + 6, y + n) for n in range(10, 23)], -1)
    ubah_tingkat(gambar, [(x + 31, y + n) for n in range(8, 24)], -1)
    for kiri in (x - 6, x + 32):
        bulat(gambar, (kiri, y + 5, kiri + 10, y + 26), BULU_TELINGA)
        # Helai panjang searah jatuhnya telinga.
        for dx, atas, bawah in ((3, 12, 17), (5, 17, 23), (7, 11, 16)):
            draw.line((kiri + dx, y + atas, kiri + dx, y + bawah), fill=BULU_TELINGA[1])
        draw.line((kiri + 4, y + 9, kiri + 4, y + 14), fill=BULU_TELINGA[4])
    # Moncong tanpa garis tepi, supaya wajahnya lembut.
    bulat(gambar, (x + 10, y + 16, x + 26, y + 28), KREM, garis=False)
    draw.ellipse((x + 15, y + 16, x + 21, y + 19), fill=GARIS)
    draw.point((x + 17, y + 17), fill=ABU)
    for pipi in (x + 6, x + 27):
        # Tepi pipi lebih pucat supaya membaur dengan bulu.
        draw.rectangle((pipi, y + 18, pipi + 3, y + 21), fill=PIPI_LEMBUT)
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
    bulat(gambar, (x, y, x + 8, y + 8), EMAS, titik=0)


def coco_duduk(ujung_ekor, turun=0, tangan=46):
    """Kanvas berisi Coco duduk tanpa mata dan mulut, serta letak kepalanya.

    `turun` = berapa piksel kepala merunduk (dipakai ancang-ancang lompat).
    `tangan` = tinggi kaki depan; angka lebih kecil berarti terangkat.
    """
    gambar, draw = kanvas()
    ekor(gambar, (40, 54), ujung_ekor)
    bulat(gambar, (20, 34, 44, 61), BULU_BADAN)
    bulat(gambar, (26, 38, 38, 57), KREM, garis=False)
    helai(gambar, 20, 34, [(4, 20), (20, 19), (22, 12), (3, 10), (11, 17), (14, 14)], -1)
    # Bayangan kepala jatuh di badan.
    ubah_tingkat(
        gambar, [(x, y) for x in range(20, 45) for y in range(40 + turun, 46 + turun)], -1
    )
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
    atas = 31 - napas_badan
    bulat(gambar, (22, atas, 61, 61), BULU_BADAN)
    helai(gambar, 22, atas, [(22, 3), (27, 5), (31, 8), (34, 13), (30, 17), (36, 18)], -1)
    helai(gambar, 22, atas, [(25, 3), (29, 9), (33, 17)], 1)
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
