"""GIF animasi keempat ekspresi Coco untuk README dan CHANGELOG (#167).

Pakai (dari akar repo, butuh Pillow dari requirements-tools.txt):
    python tools/buat_gif.py          # menulis docs/gambar/coco_animasi.gif

Gambarnya diambil dari sprite di assets/sprites/, jadi GIF selalu sama dengan Coco di widget.
"""
import sys
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[1]
SPRITE = REPO / "assets" / "sprites"
TUJUAN = REPO / "docs" / "gambar" / "coco_animasi.gif"

EKSPRESI = ("tidur", "senang", "waspada", "lompat")  # urutan sama dengan tabel README
SKALA = 3          # 64 px menjadi 192 px; NEAREST supaya piksel tetap tajam
JARAK = 24         # jarak antar Coco, dalam piksel hasil
JUMLAH_FRAME = 12  # kelipatan jumlah frame tiap ekspresi (4, 4, 2, 3)
DURASI_MS = 400


def _frame_ekspresi(nama: str) -> list[Image.Image]:
    berkas = sorted(SPRITE.glob(f"{nama}_*.png"))
    if not berkas:
        raise FileNotFoundError(f"Tidak ada sprite {nama}_*.png di {SPRITE}")
    sisi = 64 * SKALA
    return [
        Image.open(b).convert("RGBA").resize((sisi, sisi), Image.Resampling.NEAREST)
        for b in berkas
    ]


def buat_gif(tujuan: Path = TUJUAN) -> Path:
    semua = [_frame_ekspresi(n) for n in EKSPRESI]
    sisi = 64 * SKALA
    lebar = len(semua) * sisi + (len(semua) - 1) * JARAK
    frames = []
    for i in range(JUMLAH_FRAME):
        kanvas = Image.new("RGBA", (lebar, sisi), (0, 0, 0, 0))
        for kolom, frame_ekspresi in enumerate(semua):
            kanvas.paste(frame_ekspresi[i % len(frame_ekspresi)], (kolom * (sisi + JARAK), 0))
        frames.append(kanvas)
    tujuan = Path(tujuan)
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    # disposal=2: tiap frame digambar di atas latar kosong, jadi tidak ada sisa frame lama.
    frames[0].save(
        tujuan, save_all=True, append_images=frames[1:], duration=DURASI_MS, loop=0, disposal=2
    )
    return tujuan


if __name__ == "__main__":
    print(f"Ditulis: {buat_gif()}")
    sys.exit(0)
