<p align="center">
  <img src="assets/logo.svg" alt="Coco, maskot CtrlCoco" width="200">
</p>

<h1 align="center">CtrlCoco</h1>

<p align="center">
  <em>Ctrl your day, with Coco.</em>
</p>

<p align="center">
  <a href="https://github.com/samuel-geraldo/ctrl-coco/actions/workflows/tests.yml"><img src="https://github.com/samuel-geraldo/ctrl-coco/actions/workflows/tests.yml/badge.svg?branch=main" alt="tests"></a>
  <a href="https://github.com/samuel-geraldo/ctrl-coco/actions/workflows/tests.yml"><img src="https://raw.githubusercontent.com/samuel-geraldo/ctrl-coco/badges/cakupan.svg" alt="cakupan tes"></a>
  <a href="https://github.com/samuel-geraldo/ctrl-coco/blob/main/LICENSE"><img src="https://img.shields.io/github/license/samuel-geraldo/ctrl-coco" alt="Lisensi MIT"></a>
  <img src="https://img.shields.io/badge/python-3.14-blue" alt="Python 3.14">
  <img src="https://img.shields.io/badge/GUI-PySide6-41cd52" alt="PySide6">
  <img src="https://img.shields.io/badge/status-work%20in%20progress-orange" alt="status">
</p>

CtrlCoco adalah widget desktop pribadi untuk memantau task, deadline, dan streak harian. Maskotnya **Coco**, anjing campuran mirip golden retriever milik penulis: ekspresinya berubah sesuai keadaan hari itu, jadi status pekerjaan terlihat sekilas tanpa membuka aplikasi apa pun.

Proyek ini sekaligus latihan membangun aplikasi kecil secara utuh dan rapi: desain data, logika yang terpisah dari tampilan, tes otomatis, CI, dan alur kerja issue → branch → pull request. Cerita masalah, data, dan keputusan di baliknya ada di [studi kasus](docs/studi-kasus.md).

## Fitur

- Widget tanpa bingkai, selalu di atas jendela lain, latar tembus pandang, bisa digeser dengan mouse
- Menampilkan streak dan task terdekat berdeadline dalam gelembung bicara Coco
- Ekspresi Coco mengikuti kondisi (waspada, senang, tidur) dengan animasi frame bergantian; klik Coco membuatnya bereaksi, dan Coco melompat merayakan log yang valid, task selesai, dan tonggak streak (3, 7, 14, dan 30 hari)
- Menu klik kanan: catat log hari ini (atau hari yang terlewat), tambah task (dan area baru, dengan tombol deadline cepat), selesaikan task (bisa dibatalkan), buka Ringkasan dan Tinjauan mingguan, ekspor data ke CSV, dan jalan otomatis saat Windows menyala (dari `.exe`)
- Jendela Ringkasan 12 minggu: heatmap hari valid, streak terpanjang, completion rate per area, on-time rate, median waktu penyelesaian per area, dan produktivitas per hari dalam seminggu
- Jendela Tinjauan mingguan 7 hari terakhir: task selesai, task terlambat, hari valid, dan streak
- Form muncul di samping Coco, jadi Coco tetap terlihat
- Data dibaca ulang otomatis setiap 60 detik dan tersimpan lokal di SQLite

<p align="center">
  <img src="docs/gambar/coco_animasi.gif" alt="Animasi Coco: tidur, senang, waspada, dan melompat" width="560">
</p>

<table>
  <tr>
    <td width="25%" align="center" valign="bottom"><img src="docs/gambar/widget_tidur.png" alt="Coco tidur: belum ada log hari ini" width="170"></td>
    <td width="25%" align="center" valign="bottom"><img src="docs/gambar/widget_senang.png" alt="Coco senang: log hari ini lengkap" width="170"></td>
    <td width="25%" align="center" valign="bottom"><img src="docs/gambar/widget_waspada.png" alt="Coco waspada: ada task dengan deadline kurang dari 24 jam" width="170"></td>
    <td width="25%" align="center" valign="bottom"><img src="docs/gambar/widget_lompat.png" alt="Coco lompat: merayakan streak 7 hari" width="170"></td>
  </tr>
  <tr>
    <td width="25%" align="center" valign="top"><b>Tidur</b><br>Log hari ini belum lengkap</td>
    <td width="25%" align="center" valign="top"><b>Senang</b><br>Claude Code dan GitHub tercatat</td>
    <td width="25%" align="center" valign="top"><b>Waspada</b><br>Deadline kurang dari 24 jam atau lewat</td>
    <td width="25%" align="center" valign="top"><b>Lompat</b><br>Merayakan log, task selesai, atau tonggak streak</td>
  </tr>
</table>

<p align="center">
  <img src="docs/gambar/ringkasan.png" alt="Jendela Ringkasan: heatmap hari valid, completion rate per area, dan statistik lain dari data contoh" width="382">
</p>

Semua gambar di atas dibuat otomatis dari data contoh fiktif (lihat [Membuat gambar README](#membuat-gambar-readme)), bukan dari data pribadi. Gambar Coco dibuat dengan AI (Google Gemini) atas permintaan Samuel, bukan digambar tangan, lalu dipotong dan dikecilkan dengan skrip; caranya ada di bagian [Sprite](#sprite).

### Coco dan suasana hatinya

Coco hanya punya satu kondisi pada satu waktu. Aturan diperiksa berurutan, yang pertama cocok menang:

| Kondisi | Kapan | Kenapa urutannya begini |
|---|---|---|
| **Waspada** | Ada task `todo` yang deadline-nya sudah lewat atau kurang dari 24 jam lagi | Deadline yang mepet lebih mendesak daripada streak |
| **Senang** | Hari ini valid: Claude Code **dan** GitHub sudah tercatat | Hari ini sudah beres |
| **Tidur** | Selain itu (belum ada log, atau baru satu aktivitas) | Belum ada yang perlu dirayakan atau ditakutkan |

Aturan lengkap dan alasannya ada di [`docs/keputusan.md`](docs/keputusan.md).

**Streak** dihitung mundur dari hari ini (atau dari kemarin kalau hari ini belum valid), dan tidak disimpan di database: selalu dihitung ulang dari `daily_log`, jadi tidak bisa tidak sinkron.

### Menu klik kanan

Klik kiri lalu seret untuk menggeser widget; klik dua kali untuk mencatat log hari ini. Klik kanan untuk membuka menu: **Log hari ini…**, **Tambah task…**, **Ubah task…**, **Selesaikan task…**, **Batalkan selesai…**, **Cari…**, **Ringkasan…**, **Tinjauan mingguan…**, **Ekspor CSV…**, **Jalan otomatis saat Windows menyala** (kotak centang), dan **Keluar** untuk menutup.

### Mencatat log hari ini

Klik kanan widget lalu pilih **Log hari ini…**. Centang **Claude Code** dan/atau **GitHub** sesuai aktivitas hari ini, isi catatan bila perlu, lalu klik **Simpan**. Jika log hari ini sudah pernah diisi, form langsung menampilkan isinya.

Untuk mengisi hari yang terlewat, ganti **Tanggal** di bagian atas form (bawaannya hari ini). Isian langsung berganti ke log tanggal itu, dan **Simpan** menulis ke tanggal yang dipilih.

- Catatan yang tidak diubah tetap tersimpan; catatan yang dikosongkan dihapus.
- Hari dihitung valid untuk streak jika kedua kotak dicentang. Setelah tersimpan, streak dan ekspresi Coco langsung berubah.
- Tanggal bisa dipilih dari 30 hari lalu sampai hari ini; tanggal masa depan ditolak.
- Perubahan yang belum disimpan hilang bila tanggal diganti.
- Coco melompat hanya saat log hari ini baru menjadi valid, tidak saat mengisi tanggal lampau.

### Menambah task

Klik kanan widget lalu pilih **Tambah task…**. Form berisi:

- **Area**: pilih dari daftar, atau ketik nama area baru. Nama yang sama dengan area yang sudah ada tanpa beda huruf besar-kecil (misalnya `kuliah` untuk `Kuliah`) memakai area itu, bukan membuat area baru.
- **Judul**: wajib diisi.
- **Deadline**: opsional. **Tanpa deadline** dicentang sejak awal. Untuk memberi deadline, hilangkan centangnya lalu pilih tanggal dan jam (`dd/MM/yyyy HH:mm`, ada kalender), atau klik **Hari ini 23:59**, **Besok 23:59**, atau **Minggu depan** (7 hari lagi, pukul 23:59); tombol itu sekaligus menghilangkan centang.
- **Ulangi**: **Tidak** (bawaan), **Setiap hari**, **Setiap minggu**, atau **Setiap bulan**. Lihat [Task berulang](#task-berulang).

Klik **Simpan**. Jika ada isian yang salah, pesannya muncul di form dengan warna merah, dan isian tidak hilang, jadi bisa langsung diperbaiki. Setelah tersimpan, form tertutup dan widget langsung menampilkan task terdekat. Area baru dan task disimpan sekaligus: jika task gagal disimpan, area baru juga tidak dibuat.

### Task berulang

Untuk pekerjaan rutin, misalnya laporan mingguan, pilih **Ulangi** di form tambah atau ubah task. Task berulang wajib punya deadline. Saat task itu ditandai selesai, CtrlCoco langsung membuat task berikutnya dengan area, judul, dan pengulangan yang sama. Deadline-nya maju 1 hari, 7 hari, atau 1 bulan dari deadline sebelumnya, dengan jam yang sama.

- Bila task diselesaikan terlambat, deadline terus dimajukan sampai lewat dari waktu sekarang, jadi task yang telat tidak menumpuk.
- Bulanan memakai tanggal yang sama. Bila bulan berikutnya lebih pendek, dipakai hari terakhirnya: 31 Januari, lalu 28 Februari, lalu 31 Maret.
- **Batalkan selesai…** pada task berulang juga menghapus task berikutnya yang tadi dibuat otomatis, selama task itu belum selesai.
- Untuk menghentikan pengulangan, buka **Ubah task…** dan pilih **Ulangi: Tidak**.

### Notifikasi deadline

Saat deadline task terdekat tinggal 60 menit atau kurang, CtrlCoco mengirim notifikasi Windows di pojok kanan bawah, misalnya *Laporan praktikum: deadline 45 menit lagi.* Notifikasi tetap terlihat walau Coco tertutup jendela lain. Setiap task hanya diingatkan sekali; bila deadline-nya diubah lewat **Ubah task…**, task itu bisa diingatkan lagi. Selama CtrlCoco berjalan, ikonnya ada di area notifikasi taskbar. Klik ikon itu untuk memunculkan Coco di depan jendela lain, atau klik kanan untuk memilih **Tampilkan Coco** atau **Keluar**.

### Mengubah atau menghapus task

<img src="docs/gambar/form_ubah_task.png" alt="Form Ubah task: pilih task, lalu ubah area, judul, deadline, atau pengulangan, atau hapus task" width="450" align="right">

Salah ketik judul, salah area, atau deadline berubah? Klik kanan widget lalu pilih **Ubah task…**. Pilih task di bagian atas form (hanya task yang belum selesai, deadline paling awal di atas). Isian area, judul, dan deadline langsung terisi dengan isi task itu, dan aturannya sama dengan form tambah task. Klik **Simpan** untuk menyimpan perubahan.

Untuk menghapus, pilih task lalu klik **Hapus task** dan jawab **Yes** pada pertanyaan konfirmasi. Penghapusan tidak bisa dibatalkan, kecuali dengan [cadangan harian](#lokasi-data). Task yang sudah selesai tidak bisa diubah atau dihapus di sini, karena menjadi riwayat untuk Ringkasan dan Tinjauan mingguan; batalkan dulu status selesainya bila perlu.

### Menyelesaikan task

Klik kanan widget lalu pilih **Selesaikan task…**. Form menampilkan semua task yang belum selesai, dengan deadline paling awal di atas dan task tanpa deadline di bawah. Pilih satu task lalu klik **Tandai selesai**. Task itu langsung hilang dari task terdekat di widget.

### Membatalkan status selesai

Salah menandai task? Klik kanan widget lalu pilih **Batalkan selesai…**. Form menampilkan task yang sudah selesai, yang terakhir diselesaikan di atas. Pilih satu lalu klik **Kembalikan**. Task itu kembali belum selesai, waktu selesainya dihapus, dan widget langsung diperbarui. Riwayat perubahan status tidak disimpan.

### Mencari task dan catatan log

<img src="docs/gambar/cari.png" alt="Jendela Cari dengan kata laporan dan dua hasil task dari data contoh" width="450">

Lupa kapan mengerjakan sesuatu? Klik kanan widget lalu pilih **Cari…** dan ketik kata. Hasil langsung muncul tanpa menekan tombol. Yang dicari adalah judul task, nama area, dan catatan log harian, tanpa beda huruf besar-kecil. Tiap hasil menyebut jenisnya: task beserta area, status, dan deadline-nya, atau log beserta tanggalnya. Hasil terbaru ada di atas. Bila hasilnya lebih dari 100, yang tampil hanya 100 teratas, jadi perjelas kata pencariannya. Jendela Cari tidak menghalangi Coco, dan hanya ada satu yang terbuka.

### Tinjauan mingguan

Klik kanan widget lalu pilih **Tinjauan mingguan…**. Jendela menampilkan 7 hari terakhir, termasuk hari ini:

- **Task selesai:** task yang diselesaikan dalam 7 hari itu.
- **Task terlambat:** task yang deadline-nya jatuh dalam 7 hari itu dan tidak dipenuhi, yaitu selesai sesudah deadline, atau belum selesai padahal deadline sudah lewat. Selesai tepat pada deadline dihitung tepat waktu. Tunggakan dengan deadline lebih lama tidak dihitung.
- **Hari valid:** hari dengan Claude Code **dan** GitHub tercatat.
- **Streak saat ini:** sama dengan streak di gelembung Coco, jadi bisa lebih dari 7.

Angka dibaca saat jendela dibuka; tutup lalu buka lagi untuk memperbaruinya. Bila belum ada task atau log sama sekali, yang tampil hanya pesan "Belum ada data".

### Ekspor ke CSV

Klik kanan widget lalu pilih **Ekspor CSV…** dan pilih folder tujuan. Dua file ditulis ke folder itu, bernama tetap:

| File | Kolom |
| --- | --- |
| `task.csv` | `area`, `judul`, `tenggat`, `status`, `dibuat`, `selesai`, `ulangi` |
| `daily_log.csv` | `tanggal`, `claude_code`, `github`, `catatan` |

`area` berisi nama area. `status` bernilai `belum` atau `selesai`. `ulangi` kosong untuk task biasa, atau `harian`, `mingguan`, `bulanan` untuk [task berulang](#task-berulang). Centang log bernilai `ya` atau `tidak`, dan nilai yang kosong ditulis sebagai sel kosong. File memakai UTF-8 dengan BOM, jadi bisa langsung dibuka di Excel tanpa huruf yang rusak. Bila `task.csv` atau `daily_log.csv` sudah ada di folder itu, widget bertanya dulu sebelum menimpanya. Bila gagal menulis (misalnya folder tidak bisa ditulisi), pesan penyebabnya muncul dan widget tetap berjalan. Impor dari CSV belum ada.

### Jalan otomatis saat Windows menyala

Klik kanan widget lalu pilih **Jalan otomatis saat Windows menyala**. Bila bercentang, CtrlCoco terbuka sendiri setiap kali kamu login ke Windows; pilih sekali lagi untuk mematikannya (centangnya hilang). Centang mengikuti keadaan sebenarnya setiap menu dibuka.

- **Hanya dari `CtrlCoco.exe`.** Saat dijalankan dari sumber (`python -m ctrlcoco`) pilihan ini abu-abu, karena tidak ada `.exe` yang bisa ditunjuk.
- **Cara kerjanya:** satu entri bernama `CtrlCoco` di kunci registri `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`, berisi path `.exe` yang sedang berjalan. Tidak butuh hak administrator, dan hanya berlaku untuk akun Windows ini.
- **Bila `.exe` dipindah**, entri lama menunjuk ke tempat yang kosong dan pilihan tampil tidak bercentang. Jalankan `.exe` di lokasi barunya, lalu pilih opsi ini untuk memperbaruinya.
- **Cara lain mematikannya:** Pengaturan Windows → Aplikasi → Aplikasi mulai otomatis, atau Task Manager → tab Startup/Aplikasi startup.
- Bila Windows menolak mengubah pengaturan (misalnya karena kebijakan komputer), pesan penyebabnya muncul dan widget tetap berjalan.

## Privasi

Singkatnya: semua data lokal, tanpa akun dan jaringan. Semua data tinggal di komputer sendiri. Repo ini publik, jadi database, `.venv`, dan data pribadi tidak pernah di-commit; data contoh di `scripts/seed_demo.py` sengaja generik (kuliah, portofolio).

## Cara instal

### Dari .exe (tanpa Python)

Unduh `CtrlCoco.exe` lalu jalankan; Python tidak perlu terpasang. GitHub Release v0.1.0 belum terbit. Sementara itu, `.exe` bisa diunduh sebagai artifact **CtrlCoco-exe** dari workflow **build-exe** di tab Actions (langkahnya ada di [Membangun CtrlCoco.exe](#membangun-ctrlcocoexe)).

### Dari sumber (butuh Python)

Butuh Python 3.11 atau lebih baru (dikembangkan dan diuji di 3.14) dan Windows.

CMD:

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set PYTHONPATH=src
python -m ctrlcoco
```

PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m ctrlcoco
```

### Lokasi data

Database harian disimpan di `%APPDATA%\CtrlCoco\ctrlcoco.db` (folder dibuat otomatis), jadi tidak bergantung pada folder tempat widget dijalankan dan tidak ikut masuk repo.

Setiap kali CtrlCoco dibuka, satu cadangan per hari disimpan di `%APPDATA%\CtrlCoco\cadangan\ctrlcoco-YYYY-MM-DD.db`, sebelum skema database diperbarui. Hanya 7 cadangan terbaru yang disimpan. Bila cadangan gagal dibuat (misalnya disk penuh), CtrlCoco tetap terbuka seperti biasa.

Cara memulihkan dari cadangan: tutup CtrlCoco (klik kanan, Keluar), lalu di CMD:

```bat
cd /d "%APPDATA%\CtrlCoco"
ren ctrlcoco.db ctrlcoco-rusak.db
copy cadangan\ctrlcoco-2026-12-16.db ctrlcoco.db
```

Ganti tanggalnya dengan cadangan yang ingin dipakai, lalu buka CtrlCoco lagi.

### Mencoba dengan data contoh

Untuk melihat widget terisi tanpa menyentuh data harianmu, jalankan skrip data contoh. Skrip menulis ke `demo.db` yang terpisah, dan menolak menimpa database yang sudah berisi.

```bat
set PYTHONPATH=src
python scripts/seed_demo.py
python -m ctrlcoco --db "%APPDATA%\CtrlCoco\demo.db"
```

Isinya data fiktif untuk 60 hari terakhir, selalu sama untuk tanggal yang sama:

- 4 area dengan 23 task: Kuliah (6 dari 8 selesai), Portofolio (3 dari 6), Olahraga (5 dari 5), Bahasa Inggris (2 dari 4)
- Task selesai tepat waktu, terlambat, dan tanpa deadline, serta task yang masih todo, termasuk satu berdeadline hari ini 23:59 sehingga Coco waspada
- Log harian 60 hari dengan beberapa hari bolong: streak sekarang 6 hari (hari ini belum diisi), streak terpanjang 14 hari

Untuk mengisi ulang, hapus `demo.db` lalu jalankan skripnya lagi.

## FAQ

**Butuh akun atau internet?** Tidak: semua data lokal, tanpa akun dan jaringan.

**Di mana datanya disimpan?** Di `%APPDATA%\CtrlCoco\ctrlcoco.db`, lihat [Lokasi data](#lokasi-data).

**Kalau database rusak atau terhapus?** Pulihkan dari cadangan harian di `%APPDATA%\CtrlCoco\cadangan`, lihat [Lokasi data](#lokasi-data).

**Siapa yang menggambar Coco?** Gambarnya dibuat dengan AI (Google Gemini) atas permintaan Samuel, bukan digambar tangan. Pixel art gambar tangan mungkin menyusul, lihat [Sprite](#sprite).

**Bagaimana mencoba tanpa mengisi data sendiri?** Pakai data contoh, lihat [Mencoba dengan data contoh](#mencoba-dengan-data-contoh).

**Bisa dipakai di macOS atau Linux?** Belum. CtrlCoco dikembangkan dan diuji di Windows, dan build `.exe` hanya untuk Windows.

**Bisa membatalkan task yang sudah selesai?** Bisa, lihat [Membatalkan status selesai](#membatalkan-status-selesai).

**Bisa terbuka sendiri saat Windows menyala?** Bisa, dari `CtrlCoco.exe`, lihat [Jalan otomatis saat Windows menyala](#jalan-otomatis-saat-windows-menyala).

**Bisa mengimpor dari CSV?** Belum; impor CSV belum dijadwalkan.

## Cara build dan tes

### Tes

```bat
set PYTHONPATH=src
python -m pytest
```

Tes widget berjalan tanpa layar (`QT_QPA_PLATFORM=offscreen`). GitHub Actions menjalankan seluruh tes di Windows dengan Python 3.14 pada setiap pull request dan setiap push ke `main`.

### Cakupan tes

```bat
set PYTHONPATH=src
python -m pytest --cov=ctrlcoco --cov-report=term-missing
```

Di akhir keluaran tampil tabel per berkas: `Cover` adalah persentase baris yang dijalankan tes, `Missing` nomor baris yang belum pernah dijalankan, dan `TOTAL` angka keseluruhan. CI menjalankan perintah yang sama, jadi tabelnya juga ada di log job `tests`. Tidak ada ambang minimum: cakupan rendah tidak menggagalkan CI.

Badge cakupan di atas dibuat oleh CI sendiri, tanpa layanan luar: sesudah tes lulus pada push ke `main`, job `badge` menulis angka `TOTAL` ke `cakupan.svg` di branch `badges`.

### Membuat gambar README

Gambar widget dan jendela Ringkasan di README dibuat oleh skrip, bukan dipotret manual, jadi bisa dibuat ulang kapan saja dan tidak memuat data pribadi. Dari akar repo:

```bat
set PYTHONPATH=src
python scripts/seed_demo.py
python scripts/tangkapan_layar.py
```

Skrip berjalan tanpa layar dan menulis delapan PNG ke `docs/gambar/`: `widget_senang.png`, `widget_waspada.png`, `widget_tidur.png`, `widget_lompat.png`, `ringkasan.png`, `tinjauan.png` (dipakai di [studi kasus](docs/studi-kasus.md)), `form_ubah_task.png`, dan `cari.png`. Keempat ekspresi Coco dibuat dari database sementara dengan waktu tetap. Jendela Ringkasan dan Tinjauan mingguan dibaca dari `demo.db`, dan isinya mengikuti tanggal hari ini, jadi hapus `demo.db` lalu jalankan `seed_demo.py` lagi bila gambarnya sudah lama. Skrip menolak database harian.

GIF animasi Coco (`docs/gambar/coco_animasi.gif`) dibuat dari sprite di `assets/sprites/`, dengan Pillow dari `requirements-tools.txt`:

```bat
pip install -r requirements-tools.txt
python tools/buat_gif.py
```

### Cek kode (lint)

```bat
ruff check .
```

Aturan ruff ada di `pyproject.toml`. CI menjalankan perintah yang sama sebelum tes; ada temuan berarti CI gagal.

### Membangun CtrlCoco.exe

Untuk mendapat satu berkas `.exe` yang jalan tanpa Python terpasang (Windows). Dari akar repo:

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements-build.txt
python -m PyInstaller packaging/ctrlcoco.spec --noconfirm
```

Hasilnya `dist\CtrlCoco.exe`. Database tetap di `%APPDATA%\CtrlCoco\ctrlcoco.db`, sama dengan versi sumber, bukan di folder `.exe`. Folder `assets` ikut tertanam di dalam `.exe`.

Tanpa membangun sendiri: di GitHub, tab **Actions**, workflow **build-exe**, pilih **Run workflow**, lalu unduh artifact **CtrlCoco-exe** dari halaman hasilnya. Workflow yang sama berjalan pada pull request yang mengubah `src/`, `assets/`, atau `packaging/`.

### Membuat rilis

Rilis dibuat oleh workflow **rilis** saat tag versi didorong ke GitHub. Hasilnya **draft**, jadi belum terlihat publik sebelum diperiksa.

1. Di `CHANGELOG.md`, ganti judul `## [Unreleased]` menjadi versi dan tanggal, misalnya `## [0.1.0] - 2026-12-20`, lewat pull request seperti biasa.
2. Setelah di-merge, dari akar repo di branch `main` yang terbaru:

   ```bat
   git pull
   git tag v0.1.0
   git push origin v0.1.0
   ```

3. Workflow membangun `CtrlCoco.exe` dengan resep **build-exe** (termasuk uji asap), menghitung SHA256, menyusun catatan rilis dari bagian CHANGELOG versi itu dengan [`scripts/catatan_rilis.py`](scripts/catatan_rilis.py), lalu membuat draft Release dengan `.exe` dan `.sha256` terlampir. Bila CHANGELOG belum punya bagian untuk versi itu, workflow gagal dan tidak ada draft yang dibuat.
4. Buka tab **Releases**, periksa draft-nya, lalu klik **Publish release**.

## Untuk pengembang

### Sprite

Widget membaca frame animasi dari `assets/sprites/<kondisi>_<n>.png`, misalnya `senang_1.png` dan `senang_2.png`, diurutkan menurut nomornya. Ringkasnya:

- PNG 64×64 piksel dengan latar transparan, ditampilkan 3× (192×192) tanpa penghalusan
- 4 frame `senang`, 2 frame `waspada`, 4 frame `tidur`, dan 3 frame `lompat` untuk perayaan
- Kondisi yang belum punya file memakai gambar sementara, jadi sebagian sprite boleh menyusul
- Sprite baru terbaca saat widget dibuka ulang

Gambar Coco yang ada sekarang dibuat dengan AI (Google Gemini) atas permintaan Samuel, bukan digambar tangan. Lembar aslinya ada di [`tools/sumber/coco_gemini.png`](tools/sumber/coco_gemini.png). Skrip [`tools/potong_sprite.py`](tools/potong_sprite.py) memotong lembar itu per pose, membuang latarnya, mengecilkannya ke 64×64, dan membuat frame geraknya. Pixel art gambar tangan tetap terbuka di #71 sampai #73 (dan #40 untuk lompat). Ketentuan pemakaiannya ada di [assets/LICENSE-ASSETS.md](assets/LICENSE-ASSETS.md). Membuat ulang, dari akar repo:

```bat
pip install -r requirements-tools.txt
python tools/potong_sprite.py
```

Aturan lengkap, palet warna, langkah menggambar di Piskel, dan cara mencobanya ada di [`docs/sprite.md`](docs/sprite.md).

### Struktur proyek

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
  erd.md             skema 3 tabel (Mermaid) dan view
  user-stories.md    cerita pengguna per tahap
  keputusan.md       keputusan desain dan alasannya
  sprite.md          panduan menggambar sprite Coco
```

#### Pilihan desain yang sengaja

- **Logika dipisah dari tampilan.** `mood.py` dan `streak.py` adalah fungsi murni atas database, jadi bisa diuji tanpa membuka jendela.
- **Waktu dikirim sebagai parameter.** `get_mood(conn, now)` tidak memanggil `datetime.now()` sendiri, sehingga kasus seperti "tepat 24 jam sebelum deadline" atau "lewat tengah malam" bisa dites tanpa menunggu jam sungguhan.
- **Streak diturunkan, bukan disimpan.** Satu sumber kebenaran: tabel `daily_log`.
- **SQL selalu berparameter** (`?`), dan `PRAGMA foreign_keys = ON` di setiap koneksi.
- **Format tanggal ketat** (`YYYY-MM-DD` dan `YYYY-MM-DD HH:MM`): `2026-3-5` ditolak, supaya urutan teks sama dengan urutan waktu.

### Alur kerja

Satu fitur = satu issue = satu pull request (`Closes #N`). Perubahan di-review lewat tab *Files changed* sebelum di-merge, dan tiap tahap ditutup dengan recap pemahaman. Temuan audit kode dicatat sebagai issue, bukan diperbaiki diam-diam.

## Peta jalan

Mengikuti milestone di GitHub. Perubahan yang sudah masuk tercatat di [CHANGELOG.md](CHANGELOG.md).

**v0.1.0** (rilis pertama)

- [x] Tahap 1 sampai 4: ERD, inti data, streak, widget, kondisi Coco, dan animasi
- [x] Tahap 5: form tambah task, log harian, dan selesaikan task
- [x] Coco terasa hidup: gelembung bicara, klik, perayaan, form di samping Coco, deadline cepat
- [x] Jendela Ringkasan: heatmap, streak terpanjang, completion rate, on-time rate
- [x] Ekspor CSV
- [x] Data contoh 60 hari, lint di CI, dependensi terkunci, dan LICENSE MIT
- [x] Lokasi aset yang benar di `.exe` dan build `.exe` lewat GitHub Actions
- [x] Tahap 6: jendela Tinjauan mingguan
- [x] Analitik: waktu penyelesaian task per area dan produktivitas per hari dalam seminggu
- [x] SQL view untuk statistik task
- [x] Batalkan status selesai dan isi log untuk tanggal selain hari ini
- [x] Kelas dasar form untuk tiga form
- [x] Laporan cakupan tes dan badge di README
- [x] Skrip tangkapan layar otomatis
- [x] README bergambar
- [x] Opsi jalan otomatis saat Windows menyala
- [x] Studi kasus portofolio
- [x] Cadangan database harian
- [x] Ubah dan hapus task
- [x] Notifikasi deadline dan menu ikon tray
- [x] Task berulang (harian, mingguan, bulanan)
- [x] Cari task dan catatan log
- [x] Gambar Coco untuk semua pose (golden retriever buatan AI)
- [ ] CHANGELOG dengan tanggal rilis
- [ ] GitHub Release v0.1.0 dengan `.exe`

**Sesudah v0.1.0**

- [ ] Gambar Coco buatan tangan (pixel art)

## Lisensi

Kode CtrlCoco berlisensi MIT; teks lengkapnya ada di [LICENSE](LICENSE).

Yang **tidak** termasuk lisensi MIT dan tidak boleh dipakai ulang tanpa izin: nama CtrlCoco, logo (`assets/logo.*`), dan karakter Coco beserta sprite-nya (`assets/sprites/`). Rinciannya ada di [assets/LICENSE-ASSETS.md](assets/LICENSE-ASSETS.md).

## Penulis

Samuel Geraldo Tobia Lumika, [github.com/samuel-geraldo](https://github.com/samuel-geraldo)
