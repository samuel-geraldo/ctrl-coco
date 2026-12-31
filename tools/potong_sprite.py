"""Membuat sprite Coco (tidur, senang, waspada, lompat) dari satu lembar gambar AI.

Sumbernya `tools/sumber/coco_gemini.png`: empat pose berlatar magenta, dibuat dengan
Google Gemini. Skrip ini memotong tiap pose, membuang latar, mengecilkan semua pose dengan
skala yang sama ke kanvas 64x64, lalu membuat frame gerak kecil dari gambar yang sama.
Hasilnya selalu sama setiap dijalankan.

Dari akar repo:
    pip install -r requirements-tools.txt
    python tools/potong_sprite.py
"""
from pathlib import Path

from PIL import Image, ImageColor

SUMBER = Path(__file__).resolve().parent / "sumber" / "coco_gemini.png"
FOLDER_SPRITE = Path(__file__).resolve().parents[1] / "assets" / "sprites"
UKURAN = 64
LANTAI = 62  # baris piksel terbawah kaki Coco, sama di semua pose

# Satu "piksel" gambar asli lebarnya 3,6 piksel sungguhan, jadi lembar aslinya 320x240.
LEMBAR = (320, 240)
# Rentang kolom tiap pose di lembar 320x240.
POSE = {"tidur": (3, 84), "senang": (88, 155), "waspada": (168, 235), "lompat": (246, 313)}
# Satu skala untuk semua pose. Yang paling tinggi (lompat, 78) menjadi 61 piksel, sehingga
# masih ada ruang untuk naik turun.
SKALA = 0.78
MAGENTA = (255, 2, 253)

GARIS = "#6a2620"
GELAP = "#441710"
PUTIH = "#fff6ea"
# Semua warna sprite; setiap piksel dibulatkan ke warna terdekat (docs/sprite.md).
PALET = (
    GELAP, GARIS, "#833528", "#9b4a34",
    "#b1653f", "#c77646", "#d7874b", "#e19553", "#e5a261", "#f0ad61", "#f4ba6e", "#fbc77e",
    "#ce9d75", "#e4af7b", "#f9cf90", "#fad99f", "#fee7ae", PUTIH,
    "#a82c2c", "#cf4038",
)
# Merah muda hanya untuk lidah. Di luar kotak mulut (kiri, atas, kanan, bawah di dalam pose)
# warna ini tidak dipakai, supaya tidak ada bintik merah muda di bulu.
LIDAH = ("#e0776c", "#f09a8c")
KOTAK_MULUT = {"senang": (17, 24, 28, 32), "lompat": (17, 24, 28, 32)}

# Detail kecil yang rusak saat gambar dikecilkan, jadi digambar ulang piksel demi piksel.
# Titik berarti piksel lama dibiarkan. Mata di bawah ini mata kiri; mata kanan cerminannya.
KODE = {"K": GELAP, "C": GARIS, "P": PUTIH, "o": "#c8861e", "O": "#f0b62e", "X": "#ffdf6a"}
MATA = (".KKK.", "PKPKK", "PKKKK", "PKCCK", ".KCK.")
LIONTIN = ("OXX", "OOX", "oOO")
# Letak (kolom, baris) mata kiri, mata kanan, dan liontin di dalam tiap pose.
LETAK_MATA = {"waspada": ((13, 11), (27, 11)), "lompat": ((15, 11), (28, 11))}
LETAK_LIONTIN = {"senang": (21, 36), "waspada": (21, 34), "lompat": (22, 36)}


def warna(kode):
    return ImageColor.getrgb(kode) + (255,)


def magenta(piksel):
    """Seberapa magenta sebuah piksel: sekitar 252 di latar, di bawah nol pada bulu."""
    r, g, b = piksel[:3]
    return min(r, b) - g


def baca_lembar(path=SUMBER):
    """Lembar 320x240 tanpa latar: satu titik di tengah tiap kotak, rona ungu tepi dibuang."""
    asli = Image.open(path).convert("RGB")
    lembar = Image.new("RGBA", LEMBAR, (0, 0, 0, 0))
    for y in range(LEMBAR[1]):
        for x in range(LEMBAR[0]):
            piksel = asli.getpixel(
                (int((x + 0.5) * asli.width / LEMBAR[0]), int((y + 0.5) * asli.height / LEMBAR[1]))
            )
            kadar = magenta(piksel)
            if kadar >= 60:
                continue
            campur = max(kadar, 0) / 252
            bersih = (
                min(max(round((nilai - campur * latar) / (1 - campur)), 0), 255)
                for nilai, latar in zip(piksel, MAGENTA, strict=True)
            )
            lembar.putpixel((x, y), (*bersih, 255))
    return lembar


def terdekat(piksel, palet):
    return min(
        (warna(kode) for kode in palet),
        key=lambda w: sum((a - b) ** 2 for a, b in zip(w[:3], piksel[:3], strict=True)),
    )


def tetangga(gambar, x, y):
    """Jumlah tetangga atas, bawah, kiri, kanan yang berisi."""
    titik = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
    return sum(
        0 <= a < gambar.width and 0 <= b < gambar.height and gambar.getpixel((a, b))[3] > 0
        for a, b in titik
    )


def semua_titik(gambar):
    return [(x, y) for y in range(gambar.height) for x in range(gambar.width)]


def rapikan(gambar, kotak_mulut=(0, 0, 0, 0)):
    """Tepi tajam, warna palet, tanpa piksel yang menonjol sendirian, garis luar gelap."""
    hasil = Image.new("RGBA", gambar.size, (0, 0, 0, 0))
    for titik in semua_titik(gambar):
        piksel = gambar.getpixel(titik)
        if piksel[3] >= 115:
            kiri, atas, kanan, bawah = kotak_mulut
            di_mulut = kiri <= titik[0] < kanan and atas <= titik[1] < bawah
            hasil.putpixel(titik, terdekat(piksel, PALET + LIDAH if di_mulut else PALET))
    lepas = [t for t in semua_titik(hasil) if hasil.getpixel(t)[3] and tetangga(hasil, *t) < 2]
    for titik in lepas:
        hasil.putpixel(titik, (0, 0, 0, 0))
    return garis_luar(hasil)


def garis_luar(gambar):
    """Warnai semua piksel tepi dengan warna garis, supaya garis luarnya tidak terputus."""
    hasil = gambar.copy()
    for titik in semua_titik(gambar):
        if gambar.getpixel(titik)[3] and tetangga(gambar, *titik) < 4:
            hasil.putpixel(titik, warna(GARIS))
    return hasil


def stempel(pose, pola, letak):
    """Timpa piksel pose dengan `pola` huruf KODE, mulai dari `letak` (kolom, baris)."""
    for y, baris in enumerate(pola):
        for x, huruf in enumerate(baris):
            if huruf in KODE:
                pose.putpixel((letak[0] + x, letak[1] + y), warna(KODE[huruf]))


def potong(lembar, kondisi):
    """Satu pose yang sudah dikecilkan, tanpa ruang kosong di sekelilingnya."""
    kiri, kanan = POSE[kondisi]
    pose = lembar.crop((kiri, 0, kanan, lembar.height))
    pose = pose.crop(pose.getbbox())
    ukuran = (round(pose.width * SKALA), round(pose.height * SKALA))
    kecil = pose.resize(ukuran, Image.Resampling.LANCZOS)
    pose = rapikan(kecil, KOTAK_MULUT.get(kondisi, (0, 0, 0, 0)))
    if kondisi in LETAK_MATA:
        mata_kiri, mata_kanan = LETAK_MATA[kondisi]
        stempel(pose, MATA, mata_kiri)
        stempel(pose, [baris[::-1] for baris in MATA], mata_kanan)
    if kondisi in LETAK_LIONTIN:
        stempel(pose, LIONTIN, LETAK_LIONTIN[kondisi])
    return pose


def tempel(pose, naik=0):
    """Pose di tengah kanvas 64x64 dengan kaki di garis lantai, atau `naik` piksel di atasnya."""
    kanvas = Image.new("RGBA", (UKURAN, UKURAN), (0, 0, 0, 0))
    kanvas.paste(pose, ((UKURAN - pose.width) // 2, LANTAI + 1 - pose.height - naik))
    return kanvas


def turunkan(gambar, baris, jumlah):
    """Turunkan semua di atas `baris` sebanyak `jumlah` piksel; baris yang tertimpa hilang."""
    hasil = Image.new("RGBA", gambar.size, (0, 0, 0, 0))
    hasil.paste(gambar.crop((0, baris, *gambar.size)), (0, baris))
    hasil.paste(gambar.crop((0, 0, gambar.width, baris - jumlah)), (0, jumlah))
    return hasil


def kibas(gambar, dx):
    """Geser ujung ekor pose duduk `dx` piksel ke samping."""
    kotak = (48, 34, 58, 45)
    ujung = gambar.crop(kotak)
    hasil = gambar.copy()
    hasil.paste((0, 0, 0, 0), kotak)
    hasil.alpha_composite(ujung, (kotak[0] + dx, kotak[1]))
    return hasil


def semua_frame():
    """{nama berkas: gambar 64x64} untuk semua kondisi.

    Gerak dibuat dari satu gambar per kondisi: baris polos di dahi (tidur) atau di kaki depan
    (duduk) dihilangkan supaya bagian atasnya turun, dan ujung ekor digeser.
    """
    lembar = baca_lembar()
    pose = {kondisi: potong(lembar, kondisi) for kondisi in POSE}
    tidur, senang, waspada = (tempel(pose[k]) for k in ("tidur", "senang", "waspada"))
    dahi, kaki, dada = 46, 56, 50
    gerak = {
        # Napas pelan: penuh, turun, paling rendah, naik lagi.
        "tidur": [tidur, turunkan(tidur, dahi, 1), turunkan(tidur, dahi, 2),
                  turunkan(tidur, dahi, 1)],
        # Badan memantul sambil ekor bergoyang.
        "senang": [senang, turunkan(kibas(senang, 1), kaki, 1), kibas(senang, -1),
                   turunkan(senang, kaki, 1)],
        "waspada": [waspada, turunkan(kibas(waspada, 1), kaki, 1)],
        # Ancang-ancang memakai pose senang yang merendah, lalu puncak lompatan, lalu turun.
        "lompat": [turunkan(senang, dada, 4), tempel(pose["lompat"], naik=2),
                   tempel(pose["lompat"])],
    }
    return {
        f"{kondisi}_{n}.png": garis_luar(gambar)
        for kondisi, frame in gerak.items()
        for n, gambar in enumerate(frame, start=1)
    }


def main(folder: Path = FOLDER_SPRITE) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    hasil = []
    for nama, gambar in semua_frame().items():
        gambar.save(folder / nama)
        hasil.append(folder / nama)
    return hasil


if __name__ == "__main__":
    for path in main():
        print(f"Ditulis: {path}")
