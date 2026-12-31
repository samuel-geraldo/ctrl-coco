# Changelog

Semua perubahan penting pada CtrlCoco dicatat di berkas ini. Formatnya mengikuti [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-31

Rilis pertama CtrlCoco: widget desktop bersama Coco untuk log harian, task, dan deadline.

<p align="center">
  <img src="docs/gambar/coco_animasi.gif" alt="Animasi Coco: tidur, senang, waspada, dan melompat" width="560">
</p>

<p align="center">
  <img src="docs/gambar/ringkasan.png" alt="Jendela Ringkasan dari data contoh" width="360">
  <img src="docs/gambar/tinjauan.png" alt="Jendela Tinjauan mingguan dari data contoh" width="300">
  <img src="docs/gambar/form_ubah_task.png" alt="Form Ubah task dari data contoh" width="300">
</p>

### Added

- Rancangan data (ERD) dan user story (#1, PR #2).
- Inti data: SQLite untuk area, task, dan log harian, serta hitungan streak (#3, PR #4).
- Widget tanpa bingkai yang selalu di atas, berlatar tembus pandang, menampilkan streak dan task terdekat (#5 dan #7, PR #6 dan #8).
- Lokasi database di folder AppData dan skrip data contoh (#7, PR #8).
- Kondisi Coco (waspada, senang, tidur) dan animasi dengan sprite sementara (#9 dan #17, PR #10 dan #18).
- Form dari menu klik kanan: tambah task, log harian, dan selesaikan task (#37 dan #38, PR #51 dan #52).
- Validasi format tanggal, nama area, dan judul task (#13 dan #39, PR #14 dan #50).
- Coco lebih hidup: gelembung bicara, reaksi saat diklik, momen perayaan, form di samping Coco, dan tombol deadline cepat (#91 sampai #95, PR #99 sampai #102 dan #104).
- Jendela Ringkasan: heatmap hari valid, streak terpanjang, completion rate per area, dan on-time rate (#61 sampai #66, PR #106 sampai #111).
- Median waktu penyelesaian per area dan produktivitas per hari dalam seminggu di Ringkasan (#81 dan #82, PR #121 dan #122).
- Jendela Tinjauan mingguan untuk 7 hari terakhir (#80, PR #128).
- Membatalkan status selesai pada task (#55, PR #123).
- Mengisi log untuk tanggal lampau, sampai 30 hari ke belakang (#56, PR #124).
- Ekspor task dan log harian ke CSV (#43, PR #112).
- Data contoh 60 hari, termasuk task yang selesai minggu ini untuk Tinjauan mingguan (#79 dan #148, PR #105 dan #149).
- Build `CtrlCoco.exe` dengan PyInstaller sebagai artifact di GitHub Actions (#75, PR #114).
- Skrip tangkapan layar untuk README (#88, PR #117).
- Gambar widget (tidur, senang, waspada, lompat) dan jendela Ringkasan di README (#77 dan #163, PR #143 dan #164).
- Workflow rilis: tag versi membuat draft GitHub Release dengan `.exe`, SHA256, dan catatan dari CHANGELOG (#78, PR #144).
- Panduan menggambar sprite (#70, PR #103).
- Lisensi MIT untuk kode, dengan nama, logo, dan karakter Coco dikecualikan (#87, PR #115).
- Tes otomatis, lint ruff, dan laporan cakupan tes di CI (#15, #67, dan #68, PR #16, #97, dan #125).
- Badge cakupan tes di README, dibuat oleh CI sendiri tanpa layanan luar (#126, PR #130).
- Sprite Coco untuk senang, waspada, tidur, dan melompat saat merayakan. Gambarnya golden retriever buatan AI (Google Gemini), dipotong dan dikecilkan oleh `tools/potong_sprite.py`, menggantikan sprite sementara buatan skrip (#71 sampai #73, #146, #161, dan #165, PR #140, #147, #162, dan #166).
- Opsi jalan otomatis saat Windows menyala dari menu klik kanan, khusus `.exe` (#76, PR #133).
- Studi kasus: masalah, data, dan keputusan di balik CtrlCoco, dengan contoh SQL yang dicocokkan tesnya dan gambar Ringkasan serta Tinjauan mingguan (#85, PR #138 dan #145).
- Cadangan database otomatis, satu per hari sebelum migrasi, 7 terbaru disimpan (#153, PR #156).
- Ubah dan hapus task yang belum selesai lewat menu **Ubah task…** (#154, PR #157).
- Notifikasi Windows saat deadline task terdekat tinggal 60 menit, dengan ikon CtrlCoco di area notifikasi taskbar (#155, PR #158).
- Menu ikon tray: klik untuk memunculkan Coco, klik kanan untuk **Tampilkan Coco** atau **Keluar** (#159, PR #160).
- Task berulang setiap hari, minggu, atau bulan: menyelesaikannya langsung membuat task berikutnya (#169, PR #170).
- Jendela **Cari…** untuk mencari judul task, nama area, dan catatan log harian (#171, PR #172).
- Kolom `ulangi` di `task.csv` hasil ekspor, untuk task berulang (#173, PR #174).
- Pilihan **Coco jalan-jalan** di menu klik kanan: Coco melompat-lompat pelan di atas taskbar saat senang (#185, PR #186).
- Posisi Coco di layar dan pilihan jalan-jalan diingat setelah CtrlCoco dibuka ulang, di `pengaturan.json` (#187, PR #188).

### Changed

- Waktu tunggu kunci database menjadi 1 detik supaya widget tidak lama membeku (#47, PR #89).
- Versi dependensi dikunci dan akhir baris diseragamkan lewat `.gitattributes` (#69, PR #96).
- Ketiga form memakai satu kelas dasar (#57, PR #118).
- Statistik task selesai dibaca lewat view `v_task_selesai`; skema database naik ke versi 3 (#83, PR #119).
- Skema database naik ke versi 4 untuk task berulang, tanpa menyalin data lama (#169, PR #170).
- README disusun ulang, dengan logo dan peta jalan per milestone (#32 dan #77, PR #33, #116, dan #120).
- README diringkas ke hal penting; panduan pemakaian pindah ke `docs/panduan.md` dan urusan pengembang ke `docs/pengembangan.md` (#181, PR #182).

### Fixed

- Tulis yang gagal tidak lagi meninggalkan transaksi terbuka yang mengunci database (#19 dan #31, PR #27 dan #35).
- Format tanggal dijaga database, sehingga baris bertanggal salah tidak lagi membuat widget gagal dijalankan (#21, PR #34).
- Mengisi ulang log tanpa catatan tidak lagi menghapus catatan lama (#24, PR #29).
- Skrip data contoh tidak lagi menimpa log harian asli (#20, PR #28).
- Error database saat startup dan refresh ditangani dan ditampilkan (#22, PR #48).
- Pesan muncul bila folder data tidak bisa dibuat (#54, PR #60).
- Daftar di form Selesaikan task dimuat ulang bila task tidak ditemukan (#53, PR #59).
- Aset ditemukan dengan benar saat berjalan dari `.exe` (#74, PR #113).
- Koneksi database ditutup saat aplikasi keluar dan di dalam tes (#127, PR #129).
- Gelembung bicara Coco tidak lagi terpotong saat kalimatnya panjang (#141, PR #142).
- CtrlCoco tetap bisa dibuka tanpa modul registri Windows (`winreg`); menu jalan otomatis cukup nonaktif (#150, PR #152).
- Notifikasi deadline muncul untuk setiap task yang mendekati deadline, tidak hanya yang terdekat, jadi task lain yang telat tidak menghalanginya (#175, PR #178).
- Task bulanan bertanggal 31 kembali ke tanggal 31 setelah melewati bulan pendek, bukan tertahan di 28 (#176, PR #179).
- CtrlCoco tidak lagi macet tanpa pesan bila database dikunci program lain saat cadangan harian dibuat; pesan error muncul setelah 1 detik seperti semula (#177, PR #180).

### Removed

- `assets/coco.png`, karena lisensinya tidak jelas (#23, PR #36).

[Unreleased]: https://github.com/samuel-geraldo/ctrl-coco/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/samuel-geraldo/ctrl-coco/releases/tag/v0.1.0
