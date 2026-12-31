# Pengembangan CtrlCoco

Catatan untuk yang ingin menjalankan tes, membangun `.exe`, membuat rilis, atau mengubah kode. Cara memakai aplikasinya ada di [panduan](panduan.md).

## Tes

```bat
set PYTHONPATH=src
python -m pytest
```

Tes widget berjalan tanpa layar (`QT_QPA_PLATFORM=offscreen`). GitHub Actions menjalankan seluruh tes di Windows dengan Python 3.14 pada setiap pull request dan setiap push ke `main`.

## Cakupan tes

```bat
set PYTHONPATH=src
python -m pytest --cov=ctrlcoco --cov-report=term-missing
```

Di akhir keluaran tampil tabel per berkas: `Cover` adalah persentase baris yang dijalankan tes, `Missing` nomor baris yang belum pernah dijalankan, dan `TOTAL` angka keseluruhan. CI menjalankan perintah yang sama, jadi tabelnya juga ada di log job `tests`. Tidak ada ambang minimum: cakupan rendah tidak menggagalkan CI.

Badge cakupan di README dibuat oleh CI sendiri, tanpa layanan luar: sesudah tes lulus pada push ke `main`, job `badge` menulis angka `TOTAL` ke `cakupan.svg` di branch `badges`.

## Membuat gambar README

Gambar widget dan jendela Ringkasan di README dibuat oleh skrip, bukan dipotret manual, jadi bisa dibuat ulang kapan saja dan tidak memuat data pribadi. Dari akar repo:

```bat
set PYTHONPATH=src
python scripts/seed_demo.py
python scripts/tangkapan_layar.py
```

Skrip berjalan tanpa layar dan menulis delapan PNG ke `docs/gambar/`: `widget_senang.png`, `widget_waspada.png`, `widget_tidur.png`, `widget_lompat.png`, `ringkasan.png`, `tinjauan.png` (dipakai di [studi kasus](studi-kasus.md)), `form_ubah_task.png`, dan `cari.png`. Keempat ekspresi Coco dibuat dari database sementara dengan waktu tetap. Jendela Ringkasan dan Tinjauan mingguan dibaca dari `demo.db`, dan isinya mengikuti tanggal hari ini, jadi hapus `demo.db` lalu jalankan `seed_demo.py` lagi bila gambarnya sudah lama. Skrip menolak database harian.

GIF animasi Coco (`docs/gambar/coco_animasi.gif`) dibuat dari sprite di `assets/sprites/`, dengan Pillow dari `requirements-tools.txt`:

```bat
pip install -r requirements-tools.txt
python tools/buat_gif.py
```

## Cek kode (lint)

```bat
ruff check .
```

Aturan ruff ada di `pyproject.toml`. CI menjalankan perintah yang sama sebelum tes; ada temuan berarti CI gagal.

## Membangun CtrlCoco.exe

Untuk mendapat satu berkas `.exe` yang jalan tanpa Python terpasang (Windows). Dari akar repo:

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements-build.txt
python -m PyInstaller packaging/ctrlcoco.spec --noconfirm
```

Hasilnya `dist\CtrlCoco.exe`. Database tetap di `%APPDATA%\CtrlCoco\ctrlcoco.db`, sama dengan versi sumber, bukan di folder `.exe`. Folder `assets` ikut tertanam di dalam `.exe`.

Tanpa membangun sendiri: di GitHub, tab **Actions**, workflow **build-exe**, pilih **Run workflow**, lalu unduh artifact **CtrlCoco-exe** dari halaman hasilnya. Workflow yang sama berjalan pada pull request yang mengubah `src/`, `assets/`, atau `packaging/`.

## Membuat rilis

Rilis dibuat oleh workflow **rilis** saat tag versi didorong ke GitHub. Hasilnya **draft**, jadi belum terlihat publik sebelum diperiksa.

1. Di `CHANGELOG.md`, ganti judul `## [Unreleased]` menjadi versi dan tanggal, misalnya `## [0.1.0] - 2026-12-20`, lewat pull request seperti biasa.
2. Setelah di-merge, dari akar repo di branch `main` yang terbaru:

   ```bat
   git pull
   git tag v0.1.0
   git push origin v0.1.0
   ```

3. Workflow membangun `CtrlCoco.exe` dengan resep **build-exe** (termasuk uji asap), menghitung SHA256, menyusun catatan rilis dari bagian CHANGELOG versi itu dengan [`scripts/catatan_rilis.py`](../scripts/catatan_rilis.py), lalu membuat draft Release dengan `.exe` dan `.sha256` terlampir. Bila CHANGELOG belum punya bagian untuk versi itu, workflow gagal dan tidak ada draft yang dibuat.
4. Buka tab **Releases**, periksa draft-nya, lalu klik **Publish release**.

## Sprite

Widget membaca frame animasi dari `assets/sprites/<kondisi>_<n>.png`, misalnya `senang_1.png` dan `senang_2.png`, diurutkan menurut nomornya. Ringkasnya:

- PNG 64×64 piksel dengan latar transparan, ditampilkan 3× (192×192) tanpa penghalusan
- 4 frame `senang`, 2 frame `waspada`, 4 frame `tidur`, dan 3 frame `lompat` untuk perayaan
- Kondisi yang belum punya file memakai gambar sementara, jadi sebagian sprite boleh menyusul
- Sprite baru terbaca saat widget dibuka ulang

Gambar Coco yang ada sekarang dibuat dengan AI (Google Gemini) atas permintaan Samuel, bukan digambar tangan. Lembar aslinya ada di [`tools/sumber/coco_gemini.png`](../tools/sumber/coco_gemini.png). Skrip [`tools/potong_sprite.py`](../tools/potong_sprite.py) memotong lembar itu per pose, membuang latarnya, mengecilkannya ke 64×64, dan membuat frame geraknya. Pixel art gambar tangan tetap terbuka di #71 sampai #73 (dan #40 untuk lompat). Ketentuan pemakaiannya ada di [assets/LICENSE-ASSETS.md](../assets/LICENSE-ASSETS.md). Membuat ulang, dari akar repo:

```bat
pip install -r requirements-tools.txt
python tools/potong_sprite.py
```

Aturan lengkap, palet warna, langkah menggambar di Piskel, dan cara mencobanya ada di [`docs/sprite.md`](sprite.md).

## Struktur proyek

```text
src/ctrlcoco/
  db.py        koneksi SQLite, skema, lokasi database
  cadangan.py  cadangan database harian, 7 terbaru (tanpa Qt)
  data.py      tambah dan baca area, task, daily_log (validasi tanggal ketat)
  streak.py    hitung streak dari daily_log
  mood.py      get_mood(conn, now): waspada, senang, atau tidur
  pengingat.py kapan notifikasi deadline dikirim: 60 menit, sekali per task (tanpa Qt)
  pesan.py     kalimat gelembung bicara Coco (tanpa Qt)
  klik.py      membedakan klik dari seret (tanpa Qt)
  perayaan.py  kapan Coco merayakan (tanpa Qt)
  posisi.py    posisi form di samping Coco (tanpa Qt)
  aset.py      lokasi folder assets (dari kode atau di dalam .exe)
  autostart.py jalan otomatis saat Windows menyala: entri Run di registri (tanpa Qt)
  sprites.py   muat frame sprite, gambar sementara bila file tidak ada
  widget.py    jendela widget (PySide6), dua QTimer: animasi dan refresh
  form_dasar.py kelas dasar bersama untuk form
  form_task.py form tambah task (QDialog) yang dibuka dari menu klik kanan
  form_ubah_task.py form ubah dan hapus task (turunan form tambah task)
  jendela_cari.py jendela pencarian task, area, dan catatan log
  jalan.py     langkah Coco jalan-jalan di atas taskbar (tanpa Qt)
  pengaturan.py posisi Coco dan pilihan jalan-jalan di pengaturan.json (tanpa Qt)
  deadline.py  deadline untuk tombol cepat (tanpa Qt)
  form_log.py  form log harian (pilih tanggal, centang Claude Code dan GitHub, catatan)
  form_selesai.py form untuk menandai task selesai
  form_batalkan.py form untuk mengembalikan task selesai ke belum selesai
  analytics.py metrik untuk jendela Ringkasan dan Tinjauan mingguan (tanpa Qt)
  ringkasan.py jendela Ringkasan (rentang 12 minggu, pesan bila belum ada data)
  tinjauan.py  jendela Tinjauan mingguan (7 hari terakhir, hanya menampilkan)
  heatmap.py   heatmap kalender hari valid (satu sel per hari, hanya menggambar)
  grafik_area.py grafik batang completion rate per area dan teks on-time rate
  export.py    ekspor task dan daily_log ke CSV (tanpa Qt)
  __main__.py  titik masuk python -m ctrlcoco
packaging/
  ctrlcoco.spec konfigurasi build PyInstaller (satu .exe)
  entry.py      titik masuk .exe
scripts/
  seed_demo.py data contoh 60 hari ke database terpisah
  tangkapan_layar.py membuat gambar README
  badge_cakupan.py membuat badge cakupan tes (dipakai CI)
  catatan_rilis.py menyusun catatan GitHub Release dari CHANGELOG (dipakai CI)
tools/
  potong_sprite.py    memotong gambar AI Coco menjadi sprite 64×64 (butuh Pillow)
  sumber/             lembar gambar asli dari Gemini
tests/         pytest, database di memori, widget diuji tanpa layar
docs/
  panduan.md         panduan memakai tiap menu, lokasi data, dan FAQ
  pengembangan.md    tes, build, rilis, sprite, dan struktur proyek (berkas ini)
  studi-kasus.md     masalah, data, dan keputusan di balik proyek
  erd.md             skema 3 tabel (Mermaid) dan view
  user-stories.md    cerita pengguna per tahap
  keputusan.md       keputusan desain dan alasannya
  sprite.md          panduan menggambar sprite Coco
```

## Pilihan desain yang sengaja

- **Logika dipisah dari tampilan.** `mood.py` dan `streak.py` adalah fungsi murni atas database, jadi bisa diuji tanpa membuka jendela.
- **Waktu dikirim sebagai parameter.** `get_mood(conn, now)` tidak memanggil `datetime.now()` sendiri, sehingga kasus seperti "tepat 24 jam sebelum deadline" atau "lewat tengah malam" bisa dites tanpa menunggu jam sungguhan.
- **Streak diturunkan, bukan disimpan.** Satu sumber kebenaran: tabel `daily_log`.
- **SQL selalu berparameter** (`?`), dan `PRAGMA foreign_keys = ON` di setiap koneksi.
- **Format tanggal ketat** (`YYYY-MM-DD` dan `YYYY-MM-DD HH:MM`): `2026-3-5` ditolak, supaya urutan teks sama dengan urutan waktu.

## Alur kerja

Satu fitur = satu issue = satu pull request (`Closes #N`). Perubahan di-review lewat tab *Files changed* sebelum di-merge, dan tiap tahap ditutup dengan recap pemahaman. Temuan audit kode dicatat sebagai issue, bukan diperbaiki diam-diam.
