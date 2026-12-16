r"""Susun catatan rilis GitHub dari CHANGELOG.md untuk satu versi.

Dipakai workflow rilis (.github/workflows/rilis.yml). Bisa juga dicoba sendiri, dari akar repo:
    python scripts/catatan_rilis.py v0.1.0 --sha256 <hash .exe> --out catatan.md

Isi catatan: bagian `## [0.1.0] - <tanggal>` dari CHANGELOG, cara memasang, batasan yang
diketahui, dan SHA256 .exe. Bila CHANGELOG belum punya bagian untuk versi itu (masih
[Unreleased]), skrip gagal, jadi rilis tidak bisa dibuat tanpa CHANGELOG bertanggal.
"""
import argparse
import re
import sys
from pathlib import Path

CHANGELOG = Path(__file__).resolve().parents[1] / "CHANGELOG.md"

CARA_MEMASANG = """## Cara memasang

1. Unduh `CtrlCoco.exe` dari bagian **Assets** di bawah.
2. Simpan di folder mana saja, misalnya `Documents\\CtrlCoco`, lalu klik dua kali.
3. Windows bisa menampilkan peringatan SmartScreen ("Windows protected your PC") karena
   `.exe` ini tidak ditandatangani. Klik **More info** lalu **Run anyway**.
4. Data tersimpan di `%APPDATA%\\CtrlCoco\\ctrlcoco.db`. Klik kanan Coco untuk membuka menu.

Cek keaslian berkas di Command Prompt, lalu bandingkan dengan SHA256 di bawah:

```bat
certutil -hashfile CtrlCoco.exe SHA256
```
"""

BATASAN = """## Batasan yang diketahui

- Hanya untuk Windows.
- Sprite Coco masih sementara (buatan skrip); pixel art asli menyusul.
- `.exe` tidak ditandatangani, jadi peringatan SmartScreen bisa muncul saat pertama dibuka.
"""


def _nomor_versi(tag: str) -> str:
    cocok = re.fullmatch(r"v?(\d+\.\d+\.\d+)", tag.strip())
    if not cocok:
        raise ValueError(f"{tag!r} bukan versi berformat v1.2.3")
    return cocok.group(1)


def bagian_changelog(changelog: str, tag: str) -> str:
    """Isi bagian `## [versi]` dari CHANGELOG, tanpa judulnya."""
    versi = _nomor_versi(tag)
    # Berhenti di judul versi berikutnya atau di daftar tautan "[x]: url" di kaki berkas.
    pola = rf"^## \[{re.escape(versi)}\][^\n]*\n(.*?)(?=^## |^\[[^\]]+\]: |\Z)"
    cocok = re.search(pola, changelog, flags=re.MULTILINE | re.DOTALL)
    if not cocok:
        raise ValueError(f"CHANGELOG belum punya bagian ## [{versi}]")
    isi = cocok.group(1).strip()
    if not isi:
        raise ValueError(f"bagian ## [{versi}] di CHANGELOG kosong")
    return isi


def buat_catatan(changelog: str, tag: str, sha256: str) -> str:
    if not re.fullmatch(r"[0-9a-fA-F]{64}", sha256):
        raise ValueError(f"{sha256!r} bukan SHA256 (64 huruf heksadesimal)")
    return "\n\n".join(
        [
            bagian_changelog(changelog, tag),
            CARA_MEMASANG.strip(),
            BATASAN.strip(),
            f"## SHA256\n\n`CtrlCoco.exe`: `{sha256.lower()}`",
        ]
    ) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("tag", help="tag versi, misalnya v0.1.0")
    parser.add_argument("--sha256", required=True, help="SHA256 dari CtrlCoco.exe")
    parser.add_argument("--changelog", default=str(CHANGELOG), help="path CHANGELOG.md")
    parser.add_argument("--out", required=True, help="berkas tujuan catatan rilis")
    args = parser.parse_args(argv)

    try:
        catatan = buat_catatan(
            Path(args.changelog).read_text(encoding="utf-8"), args.tag, args.sha256
        )
    except ValueError as e:
        print(f"Gagal menyusun catatan rilis: {e}")
        return 1
    Path(args.out).write_text(catatan, encoding="utf-8")
    print(f"Ditulis: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
