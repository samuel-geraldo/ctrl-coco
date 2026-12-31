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

CtrlCoco adalah widget desktop Windows untuk memantau task, deadline, dan streak harian. Maskotnya **Coco**, anjing milik penulis: ekspresinya berubah sesuai keadaan hari itu, jadi status pekerjaan terlihat sekilas. Cerita di balik proyek ini ada di [studi kasus](docs/studi-kasus.md).

## Fitur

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

- **Selalu terlihat:** widget kecil di atas jendela lain, menampilkan streak dan task terdekat. Bila mau, Coco bisa jalan-jalan di atas taskbar.
- **Task:** tambah, ubah, selesaikan, dan cari task, termasuk task berulang. Notifikasi Windows muncul saat deadline tinggal 60 menit.
- **Log harian:** catat aktivitas Claude Code dan GitHub; hari dengan keduanya menambah streak.
- **Statistik:** Ringkasan 12 minggu dan Tinjauan mingguan.
- **Data:** ekspor ke CSV dan cadangan harian otomatis.

Klik kanan Coco untuk membuka semua menu. Penjelasan tiap menu ada di [panduan](docs/panduan.md).

## Sisi teknis

Dibangun dengan Python, PySide6 (Qt), dan SQLite, lalu dikemas menjadi satu `.exe` dengan PyInstaller.

```mermaid
flowchart LR
    UI["Tampilan (PySide6)<br>widget, form, Ringkasan"] --> L["Logika tanpa Qt<br>mood, streak, analytics"]
    UI --> D["Data<br>data.py, db.py"]
    L --> D
    L --> DB[("SQLite")]
    D --> DB
```

- **Logika terpisah dari tampilan.** Mood, streak, dan statistik tidak bergantung pada Qt, jadi bisa dites tanpa membuka jendela.
- **Waktu dikirim sebagai parameter.** `get_mood(conn, now)` tidak membaca jam sendiri, jadi kasus seperti "tepat 24 jam sebelum deadline" bisa dites.
- **Basis data tiga tabel:** `area`, `task`, dan `daily_log`, dengan foreign key dan `CHECK`. Query selalu berparameter. Skema lama dinaikkan otomatis lewat `PRAGMA user_version`, sesudah cadangan harian dibuat.
- **Streak dihitung, bukan disimpan.** Sumbernya hanya `daily_log`, jadi angkanya tidak bisa tidak sinkron.
- **Analitik dari SQL:** completion rate, on-time rate, dan median waktu penyelesaian per area. Statistik task selesai memakai view `v_task_selesai` yang sama.
- **Tes dan CI:** lebih dari 1.100 tes pytest. GitHub Actions menjalankan tes dan ruff di Windows pada setiap pull request, dan membangun `.exe` saat kode aplikasi berubah.

Alasan di balik tiap pilihan ada di [keputusan desain](docs/keputusan.md), dan skema lengkapnya di [ERD](docs/erd.md).

## Privasi

Semua data lokal, tanpa akun dan jaringan. Database disimpan di `%APPDATA%\CtrlCoco\ctrlcoco.db`; cara memulihkannya dari cadangan ada di [Lokasi data](docs/panduan.md#lokasi-data).

## Cara instal

**Dari `.exe` (tanpa Python).** GitHub Release belum terbit. Sementara itu, unduh artifact **CtrlCoco-exe** dari workflow **build-exe** di tab [Actions](https://github.com/samuel-geraldo/ctrl-coco/actions/workflows/build-exe.yml), lalu jalankan `CtrlCoco.exe`.

**Dari sumber.** Butuh Windows dan Python 3.11 atau lebih baru. Di CMD, dari folder repo:

```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set PYTHONPATH=src
python -m ctrlcoco
```

Untuk mencobanya tanpa mengisi data sendiri, pakai [data contoh](docs/panduan.md#mencoba-dengan-data-contoh).

## Dokumentasi

- [Panduan](docs/panduan.md): cara memakai tiap menu, lokasi data, dan FAQ
- [Pengembangan](docs/pengembangan.md): tes, build `.exe`, rilis, sprite, dan struktur proyek
- [Studi kasus](docs/studi-kasus.md): masalah, data, dan keputusan di balik proyek

## Status

Fitur untuk v0.1.0 sudah lengkap, tetapi rilisnya belum terbit. Perubahan tercatat di [CHANGELOG](CHANGELOG.md), dan rencana berikutnya ada di [milestone GitHub](https://github.com/samuel-geraldo/ctrl-coco/milestones).

## Lisensi

Kode CtrlCoco berlisensi MIT; teks lengkapnya ada di [LICENSE](LICENSE).

Yang **tidak** termasuk lisensi MIT dan tidak boleh dipakai ulang tanpa izin: nama CtrlCoco, logo (`assets/logo.*`), dan karakter Coco beserta sprite-nya (`assets/sprites/`). Rinciannya ada di [assets/LICENSE-ASSETS.md](assets/LICENSE-ASSETS.md).

## Penulis

Samuel Geraldo Tobia Lumika, [github.com/samuel-geraldo](https://github.com/samuel-geraldo)
