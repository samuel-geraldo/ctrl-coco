# Studi kasus: CtrlCoco

CtrlCoco adalah widget desktop pribadi untuk memantau task, deadline, dan konsistensi harian. Dokumen ini menceritakan masalah, data, dan keputusan di baliknya tanpa perlu membaca kodenya.

## Masalah yang diselesaikan

Status pekerjaan hari ini (deadline mana yang mepet, apakah kebiasaan harian sudah dijalankan) mudah terlewat bila harus membuka aplikasi lain dulu. CtrlCoco menaruhnya di desktop: Coco, maskotnya, selalu terlihat di atas jendela lain dan ekspresinya mengikuti keadaan.

| Kondisi Coco | Artinya |
|---|---|
| Waspada | Ada task belum selesai yang deadline-nya lewat atau kurang dari 24 jam lagi |
| Senang | Hari ini valid |
| Tidur | Selain itu |

Mencatat harus sama cepatnya dengan melihat, jadi task, log harian, dan status selesai diisi dari menu klik kanan. Semua data tersimpan lokal, tanpa akun dan jaringan.

## Data yang dicatat

Database SQLite dengan tiga tabel. Rincian kolom dan aturannya ada di [ERD](erd.md).

| Tabel | Satu baris berarti | Kolom penting |
|---|---|---|
| `area` | Satu kelompok kegiatan | `name` |
| `task` | Satu pekerjaan | `area_id`, `title`, `deadline`, `status`, `created_at`, `completed_at` |
| `daily_log` | Satu hari | `log_date`, `claude_code`, `github`, `note` |

- Satu area punya banyak task. `daily_log` berdiri sendiri karena hanya mencatat aktivitas per hari.
- **Hari valid** adalah hari dengan `claude_code = 1` dan `github = 1`. Keduanya dicentang manual.
- View `v_task_selesai` menggabungkan task selesai dengan nama areanya dan menambah penanda `tepat_waktu`: 1 tepat waktu, 0 terlambat, kosong bila tanpa deadline.

## Pertanyaan yang dijawab

Jendela **Ringkasan** melihat 12 minggu (84 hari) terakhir. Jendela **Tinjauan mingguan** melihat 7 hari terakhir. Keduanya termasuk hari ini.

| Pertanyaan | Metrik |
|---|---|
| Di area mana task paling banyak tuntas? | Completion rate per area |
| Seberapa sering task selesai sebelum deadline? | On-time rate |
| Berapa lama task biasanya diselesaikan? | Median waktu penyelesaian per area |
| Hari apa saya paling produktif? | Task selesai dan hari valid per hari dalam seminggu |
| Kapan saja saya konsisten, dan berapa lama paling panjang? | Heatmap hari valid dan streak terpanjang |
| Bagaimana minggu ini? | Task selesai, task terlambat, hari valid, streak |

Kedua jendela, diisi data contoh fiktif dari `scripts/seed_demo.py`:

![Jendela Ringkasan: heatmap hari valid 12 minggu, streak terpanjang, completion rate per area, on-time rate, median waktu penyelesaian, dan produktivitas per hari](gambar/ringkasan.png)

![Jendela Tinjauan mingguan: rentang 7 hari, task selesai, task terlambat, hari valid, dan streak saat ini](gambar/tinjauan.png)

Gambar dibuat oleh `scripts/tangkapan_layar.py` tanpa membuka widget sungguhan, jadi tidak memuat data pribadi dan bisa dibuat ulang kapan saja.

## Cara menghitungnya

Contoh kueri di bawah sama persis dengan yang ada di `src/ctrlcoco/analytics.py`, dan dijaga tes. Tanda `?` diisi sebagai parameter, biasanya tanggal awal dan akhir rentang.

### Completion rate per area

Task selesai dibagi semua task di area itu. Task masuk rentang menurut `created_at`, karena penyebutnya memuat task yang belum selesai dan hanya kolom itu yang selalu terisi. `LEFT JOIN` membuat area tanpa task tetap muncul.

```sql
SELECT area.id AS area_id,
       area.name AS nama,
       COUNT(task.id) AS total,
       COALESCE(SUM(task.status = 'done'), 0) AS selesai
FROM area
LEFT JOIN task
       ON task.area_id = area.id
      AND date(task.created_at) BETWEEN ? AND ?
GROUP BY area.id
ORDER BY area.name COLLATE NOCASE
```

### On-time rate

Dari task selesai yang punya deadline, berapa bagian yang selesai pada atau sebelum deadline.

```sql
SELECT COUNT(*) AS total,
       COALESCE(SUM(tepat_waktu), 0) AS tepat_waktu
FROM v_task_selesai
WHERE deadline IS NOT NULL
  AND date(selesai) BETWEEN ? AND ?
```

### Median waktu penyelesaian

Kueri mengambil waktu dibuat dan selesai tiap task. Selisihnya (dalam jam) dan mediannya dihitung di Python, karena SQLite tidak punya fungsi median bawaan.

```sql
SELECT area.id AS area_id,
       area.name AS nama,
       v.dibuat AS dibuat,
       v.selesai AS selesai
FROM area
LEFT JOIN v_task_selesai AS v
       ON v.area_id = area.id
      AND date(v.selesai) BETWEEN ? AND ?
ORDER BY area.name COLLATE NOCASE
```

### Produktivitas per hari dalam seminggu

`strftime('%w')` memberi 0 untuk Minggu, jadi angkanya digeser di Python supaya minggu dimulai dari Senin.

```sql
SELECT CAST(strftime('%w', selesai) AS INTEGER) AS w, COUNT(*) AS jumlah
FROM v_task_selesai
WHERE date(selesai) BETWEEN ? AND ?
GROUP BY w
```

### Hari valid dan streak terpanjang

Satu kueri menjadi dasar heatmap, streak terpanjang, dan jumlah hari valid. Deretan tanggal berurutan dihitung di Python.

```sql
SELECT log_date FROM daily_log WHERE claude_code = 1 AND github = 1 AND log_date BETWEEN ? AND ? ORDER BY log_date
```

Streak yang sedang berjalan dihitung terpisah, mundur dari hari ini, atau dari kemarin bila hari ini belum valid.

### Tinjauan mingguan

Task selesai dalam rentang:

```sql
SELECT COUNT(*) FROM v_task_selesai
WHERE date(selesai) BETWEEN ? AND ?
```

Task terlambat adalah task yang deadline-nya jatuh dalam rentang dan tidak dipenuhi. Parameter ketiga adalah waktu sekarang.

```sql
SELECT COUNT(*) FROM task
WHERE date(deadline) BETWEEN ? AND ?
  AND ((status = 'done' AND completed_at > deadline)
       OR (status = 'todo' AND deadline < ?))
```

### Ada data atau belum

Bila belum ada task maupun log, jendela menampilkan "Belum ada data", bukan angka nol.

```sql
SELECT EXISTS (SELECT 1 FROM task) OR EXISTS (SELECT 1 FROM daily_log)
```

## Keputusan desain

Alasan lengkapnya ada di [keputusan desain](keputusan.md).

| Keputusan | Alasan |
|---|---|
| "Tidak ada data" dibedakan dari 0% | Area tanpa task tidak boleh terbaca "0% selesai" |
| Streak tidak disimpan di database | Selalu dihitung ulang dari `daily_log`, jadi tidak bisa tidak sinkron setelah log dikoreksi |
| Definisi hari valid hanya di satu tempat | Semua metrik memakai aturan yang sama |
| Logika dipisah dari tampilan | Perhitungan bisa dites tanpa membuka jendela |
| Waktu dikirim sebagai parameter | Kasus seperti "tepat 24 jam sebelum deadline" bisa dites tanpa menunggu jam sungguhan |
| Grafik dibuat dari komponen Qt biasa | Tanpa pustaka grafik, jadi ukuran `.exe` tidak bertambah |
| Data lokal | Tidak butuh akun atau jaringan, dan database tidak masuk Git |

## Yang dipelajari

- **`CHECK` di SQLite meloloskan `NULL`.** Aturan baru ditolak bila hasilnya salah, bukan bila hasilnya kosong, jadi pemeriksaannya dibungkus `COALESCE(..., 0)`.
- **SQLite dan Python tidak sepakat soal tanggal.** SQLite menerima tahun 0000 dan jam 24 yang ditolak Python, sehingga format dijaga secara eksplisit di database.
- **Menunggu kunci database membekukan antarmuka.** Query berjalan di thread antarmuka, jadi waktu tunggu diturunkan dari 5 detik menjadi 1 detik.
- **Tes antarmuka punya jebakan sendiri.** Mengganti `QMenu.exec` langsung di kelas Qt tidak berpengaruh: menu asli terbuka dan tes macet.
