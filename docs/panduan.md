# Panduan memakai CtrlCoco

Penjelasan rinci tiap menu, lokasi data, dan pertanyaan umum. Cara memasangnya ada di [README](../README.md#cara-instal).

## Coco dan suasana hatinya

Coco hanya punya satu kondisi pada satu waktu. Aturan diperiksa berurutan, yang pertama cocok menang:

| Kondisi | Kapan | Kenapa urutannya begini |
|---|---|---|
| **Waspada** | Ada task `todo` yang deadline-nya sudah lewat atau kurang dari 24 jam lagi | Deadline yang mepet lebih mendesak daripada streak |
| **Senang** | Hari ini valid: Claude Code **dan** GitHub sudah tercatat | Hari ini sudah beres |
| **Tidur** | Selain itu (belum ada log, atau baru satu aktivitas) | Belum ada yang perlu dirayakan atau ditakutkan |

Aturan lengkap dan alasannya ada di [`docs/keputusan.md`](keputusan.md).

**Streak** dihitung mundur dari hari ini (atau dari kemarin kalau hari ini belum valid), dan tidak disimpan di database: selalu dihitung ulang dari `daily_log`, jadi tidak bisa tidak sinkron.

Coco juga bereaksi saat diklik, dan melompat merayakan log yang valid, task selesai, serta tonggak streak (3, 7, 14, dan 30 hari). Data dibaca ulang otomatis setiap 60 detik.

## Menu klik kanan

Klik kiri lalu seret untuk menggeser widget; klik dua kali untuk mencatat log hari ini. Klik kanan untuk membuka menu: **Log hari ini…**, **Tambah task…**, **Ubah task…**, **Selesaikan task…**, **Batalkan selesai…**, **Cari…**, **Ringkasan…**, **Tinjauan mingguan…**, **Ekspor CSV…**, **Coco jalan-jalan** (kotak centang), **Jalan otomatis saat Windows menyala** (kotak centang), dan **Keluar** untuk menutup.

## Mencatat log hari ini

Klik kanan widget lalu pilih **Log hari ini…**. Centang **Claude Code** dan/atau **GitHub** sesuai aktivitas hari ini, isi catatan bila perlu, lalu klik **Simpan**. Jika log hari ini sudah pernah diisi, form langsung menampilkan isinya.

Untuk mengisi hari yang terlewat, ganti **Tanggal** di bagian atas form (bawaannya hari ini). Isian langsung berganti ke log tanggal itu, dan **Simpan** menulis ke tanggal yang dipilih.

- Catatan yang tidak diubah tetap tersimpan; catatan yang dikosongkan dihapus.
- Hari dihitung valid untuk streak jika kedua kotak dicentang. Setelah tersimpan, streak dan ekspresi Coco langsung berubah.
- Tanggal bisa dipilih dari 30 hari lalu sampai hari ini; tanggal masa depan ditolak.
- Perubahan yang belum disimpan hilang bila tanggal diganti.
- Coco melompat hanya saat log hari ini baru menjadi valid, tidak saat mengisi tanggal lampau.

## Menambah task

Klik kanan widget lalu pilih **Tambah task…**. Form berisi:

- **Area**: pilih dari daftar, atau ketik nama area baru. Nama yang sama dengan area yang sudah ada tanpa beda huruf besar-kecil (misalnya `kuliah` untuk `Kuliah`) memakai area itu, bukan membuat area baru.
- **Judul**: wajib diisi.
- **Deadline**: opsional. **Tanpa deadline** dicentang sejak awal. Untuk memberi deadline, hilangkan centangnya lalu pilih tanggal dan jam (`dd/MM/yyyy HH:mm`, ada kalender), atau klik **Hari ini 23:59**, **Besok 23:59**, atau **Minggu depan** (7 hari lagi, pukul 23:59); tombol itu sekaligus menghilangkan centang.
- **Ulangi**: **Tidak** (bawaan), **Setiap hari**, **Setiap minggu**, atau **Setiap bulan**. Lihat [Task berulang](#task-berulang).

Klik **Simpan**. Jika ada isian yang salah, pesannya muncul di form dengan warna merah, dan isian tidak hilang, jadi bisa langsung diperbaiki. Setelah tersimpan, form tertutup dan widget langsung menampilkan task terdekat. Area baru dan task disimpan sekaligus: jika task gagal disimpan, area baru juga tidak dibuat.

## Task berulang

Untuk pekerjaan rutin, misalnya laporan mingguan, pilih **Ulangi** di form tambah atau ubah task. Task berulang wajib punya deadline. Saat task itu ditandai selesai, CtrlCoco langsung membuat task berikutnya dengan area, judul, dan pengulangan yang sama. Deadline-nya maju 1 hari, 7 hari, atau 1 bulan dari deadline sebelumnya, dengan jam yang sama.

- Bila task diselesaikan terlambat, deadline terus dimajukan sampai lewat dari waktu sekarang, jadi task yang telat tidak menumpuk.
- Bulanan memakai tanggal yang sama. Bila bulan berikutnya lebih pendek, dipakai hari terakhirnya: 31 Januari, lalu 28 Februari, lalu 31 Maret.
- **Batalkan selesai…** pada task berulang juga menghapus task berikutnya yang tadi dibuat otomatis, selama task itu belum selesai.
- Untuk menghentikan pengulangan, buka **Ubah task…** dan pilih **Ulangi: Tidak**.

## Notifikasi deadline

Saat deadline sebuah task tinggal 60 menit atau kurang, CtrlCoco mengirim notifikasi Windows di pojok kanan bawah, misalnya *Laporan praktikum: deadline 45 menit lagi.* Notifikasi tetap terlihat walau Coco tertutup jendela lain. Bila beberapa task jatuh bersamaan, semuanya digabung dalam satu notifikasi. Setiap task hanya diingatkan sekali; bila deadline-nya diubah lewat **Ubah task…**, task itu bisa diingatkan lagi. Selama CtrlCoco berjalan, ikonnya ada di area notifikasi taskbar. Klik ikon itu untuk memunculkan Coco di depan jendela lain, atau klik kanan untuk memilih **Tampilkan Coco** atau **Keluar**.

## Mengubah atau menghapus task

<img src="gambar/form_ubah_task.png" alt="Form Ubah task: pilih task, lalu ubah area, judul, deadline, atau pengulangan, atau hapus task" width="450" align="right">

Salah ketik judul, salah area, atau deadline berubah? Klik kanan widget lalu pilih **Ubah task…**. Pilih task di bagian atas form (hanya task yang belum selesai, deadline paling awal di atas). Isian area, judul, dan deadline langsung terisi dengan isi task itu, dan aturannya sama dengan form tambah task. Klik **Simpan** untuk menyimpan perubahan.

Untuk menghapus, pilih task lalu klik **Hapus task** dan jawab **Yes** pada pertanyaan konfirmasi. Penghapusan tidak bisa dibatalkan, kecuali dengan [cadangan harian](#lokasi-data). Task yang sudah selesai tidak bisa diubah atau dihapus di sini, karena menjadi riwayat untuk Ringkasan dan Tinjauan mingguan; batalkan dulu status selesainya bila perlu.

## Menyelesaikan task

Klik kanan widget lalu pilih **Selesaikan task…**. Form menampilkan semua task yang belum selesai, dengan deadline paling awal di atas dan task tanpa deadline di bawah. Pilih satu task lalu klik **Tandai selesai**. Task itu langsung hilang dari task terdekat di widget.

## Membatalkan status selesai

Salah menandai task? Klik kanan widget lalu pilih **Batalkan selesai…**. Form menampilkan task yang sudah selesai, yang terakhir diselesaikan di atas. Pilih satu lalu klik **Kembalikan**. Task itu kembali belum selesai, waktu selesainya dihapus, dan widget langsung diperbarui. Riwayat perubahan status tidak disimpan.

## Mencari task dan catatan log

<img src="gambar/cari.png" alt="Jendela Cari dengan kata laporan dan dua hasil task dari data contoh" width="450">

Lupa kapan mengerjakan sesuatu? Klik kanan widget lalu pilih **Cari…** dan ketik kata. Hasil langsung muncul tanpa menekan tombol. Yang dicari adalah judul task, nama area, dan catatan log harian, tanpa beda huruf besar-kecil. Tiap hasil menyebut jenisnya: task beserta area, status, dan deadline-nya, atau log beserta tanggalnya. Hasil terbaru ada di atas. Bila hasilnya lebih dari 100, yang tampil hanya 100 teratas, jadi perjelas kata pencariannya. Jendela Cari tidak menghalangi Coco, dan hanya ada satu yang terbuka.

## Ringkasan 12 minggu

Klik kanan widget lalu pilih **Ringkasan…**. Jendela menampilkan heatmap hari valid, streak terpanjang, completion rate per area, on-time rate, median waktu penyelesaian per area, dan produktivitas per hari dalam seminggu.

## Tinjauan mingguan

Klik kanan widget lalu pilih **Tinjauan mingguan…**. Jendela menampilkan 7 hari terakhir, termasuk hari ini:

- **Task selesai:** task yang diselesaikan dalam 7 hari itu.
- **Task terlambat:** task yang deadline-nya jatuh dalam 7 hari itu dan tidak dipenuhi, yaitu selesai sesudah deadline, atau belum selesai padahal deadline sudah lewat. Selesai tepat pada deadline dihitung tepat waktu. Tunggakan dengan deadline lebih lama tidak dihitung.
- **Hari valid:** hari dengan Claude Code **dan** GitHub tercatat.
- **Streak saat ini:** sama dengan streak di gelembung Coco, jadi bisa lebih dari 7.

Angka dibaca saat jendela dibuka; tutup lalu buka lagi untuk memperbaruinya. Bila belum ada task atau log sama sekali, yang tampil hanya pesan "Belum ada data".

## Ekspor ke CSV

Klik kanan widget lalu pilih **Ekspor CSV…** dan pilih folder tujuan. Dua file ditulis ke folder itu, bernama tetap:

| File | Kolom |
| --- | --- |
| `task.csv` | `area`, `judul`, `tenggat`, `status`, `dibuat`, `selesai`, `ulangi` |
| `daily_log.csv` | `tanggal`, `claude_code`, `github`, `catatan` |

`area` berisi nama area. `status` bernilai `belum` atau `selesai`. `ulangi` kosong untuk task biasa, atau `harian`, `mingguan`, `bulanan` untuk [task berulang](#task-berulang). Centang log bernilai `ya` atau `tidak`, dan nilai yang kosong ditulis sebagai sel kosong. File memakai UTF-8 dengan BOM, jadi bisa langsung dibuka di Excel tanpa huruf yang rusak. Bila `task.csv` atau `daily_log.csv` sudah ada di folder itu, widget bertanya dulu sebelum menimpanya. Bila gagal menulis (misalnya folder tidak bisa ditulisi), pesan penyebabnya muncul dan widget tetap berjalan. Impor dari CSV belum ada.

## Coco jalan-jalan

Klik kanan widget lalu centang **Coco jalan-jalan**. Coco turun ke tepat di atas taskbar, lalu melompat-lompat pelan ke kanan dan ke kiri, dan berbalik di tepi layar. Pilih sekali lagi untuk mematikannya; Coco diam di tempat terakhirnya.

- Coco hanya berjalan saat **senang**. Saat waspada (ada deadline dekat) atau tidur, Coco berhenti supaya gelembungnya mudah dibaca, lalu berjalan lagi begitu senang.
- Coco juga berhenti selama diseret, bereaksi karena diklik, atau merayakan.
- Pilihan ini diingat: setelah CtrlCoco dibuka ulang, Coco langsung jalan-jalan lagi bila tadinya dicentang. Lihat [Lokasi data](#lokasi-data).

## Jalan otomatis saat Windows menyala

Klik kanan widget lalu pilih **Jalan otomatis saat Windows menyala**. Bila bercentang, CtrlCoco terbuka sendiri setiap kali kamu login ke Windows; pilih sekali lagi untuk mematikannya (centangnya hilang). Centang mengikuti keadaan sebenarnya setiap menu dibuka.

- **Hanya dari `CtrlCoco.exe`.** Saat dijalankan dari sumber (`python -m ctrlcoco`) pilihan ini abu-abu, karena tidak ada `.exe` yang bisa ditunjuk.
- **Cara kerjanya:** satu entri bernama `CtrlCoco` di kunci registri `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`, berisi path `.exe` yang sedang berjalan. Tidak butuh hak administrator, dan hanya berlaku untuk akun Windows ini.
- **Bila `.exe` dipindah**, entri lama menunjuk ke tempat yang kosong dan pilihan tampil tidak bercentang. Jalankan `.exe` di lokasi barunya, lalu pilih opsi ini untuk memperbaruinya.
- **Cara lain mematikannya:** Pengaturan Windows → Aplikasi → Aplikasi mulai otomatis, atau Task Manager → tab Startup/Aplikasi startup.
- Bila Windows menolak mengubah pengaturan (misalnya karena kebijakan komputer), pesan penyebabnya muncul dan widget tetap berjalan.

## Lokasi data

Database harian disimpan di `%APPDATA%\CtrlCoco\ctrlcoco.db` (folder dibuat otomatis), jadi tidak bergantung pada folder tempat widget dijalankan dan tidak ikut masuk repo.

Posisi Coco di layar dan pilihan **Coco jalan-jalan** disimpan di `%APPDATA%\CtrlCoco\pengaturan.json`: saat CtrlCoco ditutup, saat Coco selesai diseret, dan saat jalan-jalan dinyalakan atau dimatikan. Saat dibuka, Coco kembali ke posisi itu. Bila posisi itu tidak ada di layar mana pun (misalnya monitor kedua dicabut), Coco muncul di posisi bawaan. File ini hanya berisi posisi dan satu pilihan, tanpa data task atau log; menghapusnya mengembalikan pengaturan bawaan.

Setiap kali CtrlCoco dibuka, satu cadangan per hari disimpan di `%APPDATA%\CtrlCoco\cadangan\ctrlcoco-YYYY-MM-DD.db`, sebelum skema database diperbarui. Hanya 7 cadangan terbaru yang disimpan. Bila cadangan gagal dibuat (misalnya disk penuh), CtrlCoco tetap terbuka seperti biasa.

Cara memulihkan dari cadangan: tutup CtrlCoco (klik kanan, Keluar), lalu di CMD:

```bat
cd /d "%APPDATA%\CtrlCoco"
ren ctrlcoco.db ctrlcoco-rusak.db
copy cadangan\ctrlcoco-2026-12-16.db ctrlcoco.db
```

Ganti tanggalnya dengan cadangan yang ingin dipakai, lalu buka CtrlCoco lagi.

## Mencoba dengan data contoh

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

## Menjalankan dari sumber dengan PowerShell

Langkah untuk CMD ada di [README](../README.md#cara-instal). Di PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m ctrlcoco
```

## FAQ

**Butuh akun atau internet?** Tidak: semua data lokal, tanpa akun dan jaringan.

**Di mana datanya disimpan?** Di `%APPDATA%\CtrlCoco\ctrlcoco.db`, lihat [Lokasi data](#lokasi-data).

**Kalau database rusak atau terhapus?** Pulihkan dari cadangan harian di `%APPDATA%\CtrlCoco\cadangan`, lihat [Lokasi data](#lokasi-data).

**Siapa yang menggambar Coco?** Gambarnya dibuat dengan AI (Google Gemini) atas permintaan Samuel, bukan digambar tangan. Pixel art gambar tangan mungkin menyusul, lihat [Sprite](pengembangan.md#sprite).

**Bagaimana mencoba tanpa mengisi data sendiri?** Pakai data contoh, lihat [Mencoba dengan data contoh](#mencoba-dengan-data-contoh).

**Bisa dipakai di macOS atau Linux?** Belum. CtrlCoco dikembangkan dan diuji di Windows, dan build `.exe` hanya untuk Windows.

**Bisa membatalkan task yang sudah selesai?** Bisa, lihat [Membatalkan status selesai](#membatalkan-status-selesai).

**Bisa terbuka sendiri saat Windows menyala?** Bisa, dari `CtrlCoco.exe`, lihat [Jalan otomatis saat Windows menyala](#jalan-otomatis-saat-windows-menyala).

**Bisa mengimpor dari CSV?** Belum; impor CSV belum dijadwalkan.
