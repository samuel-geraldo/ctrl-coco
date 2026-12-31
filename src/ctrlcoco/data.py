import calendar
import sqlite3
from datetime import datetime, timedelta

from ctrlcoco.db import PENGULANGAN

DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%Y-%m-%d %H:%M"


def _now_text(now: datetime | None) -> str:
    return (now or datetime.now()).strftime(TIME_FORMAT)


def _check_format(value: str, fmt: str, nama: str, contoh: str) -> None:
    """Tolak teks tanggal yang formatnya salah atau tanggalnya tidak ada di kalender."""
    try:
        # Teks diubah jadi tanggal lalu ditulis ulang. Hasilnya harus sama persis,
        # supaya "2026-3-5" (tanpa nol di depan) ikut ditolak.
        cocok = datetime.strptime(value, fmt).strftime(fmt) == value
    except ValueError:
        cocok = False
    if not cocok:
        raise ValueError(
            f"{nama} harus berformat {contoh} dan tanggalnya harus ada di kalender: {value!r}"
        )


def _wajib_isi(teks: str | None, pesan: str) -> str:
    """Buang spasi di awal dan akhir; tolak teks yang kosong atau hanya berisi spasi.

    str.strip() membuang semua jenis spasi, termasuk tab dan baris baru. Database
    menjaga aturan yang sama untuk spasi, tab, baris baru, dan CR (lihat db.CEK_NAMA).
    """
    if teks is None or not teks.strip():
        raise ValueError(pesan)
    return teks.strip()


def _cek_pengulangan(pengulangan: str | None, deadline: str | None) -> None:
    """Pengulangan harus dikenal, dan task berulang wajib punya deadline."""
    if pengulangan is None:
        return
    if pengulangan not in PENGULANGAN:
        raise ValueError(
            f"Pengulangan harus salah satu dari {', '.join(PENGULANGAN)}: {pengulangan!r}"
        )
    if deadline is None:
        raise ValueError("Task berulang wajib punya deadline")


def _hari_terakhir(waktu: datetime) -> int:
    return calendar.monthrange(waktu.year, waktu.month)[1]


def _tambah_bulan(waktu: datetime, bulan: int, hari_asal: int) -> datetime:
    """Maju sejumlah bulan ke tanggal `hari_asal`, atau hari terakhir bulan itu."""
    indeks = waktu.month - 1 + bulan
    tahun, bulan_baru = waktu.year + indeks // 12, indeks % 12 + 1
    hari = min(hari_asal, calendar.monthrange(tahun, bulan_baru)[1])
    return waktu.replace(year=tahun, month=bulan_baru, day=hari)


def deadline_berikutnya(
    deadline: str, pengulangan: str, sekarang: datetime, hari_asal: int | None = None
) -> str:
    """Deadline task berulang berikutnya: maju 1 hari, 7 hari, atau 1 bulan, minimal sekali,
    dan terus maju sampai lewat dari `sekarang` (task yang telat tidak menumpuk).

    Bulanan memakai tanggal `hari_asal` (bawaan: tanggal di `deadline`), jadi
    31 Jan -> 28 Feb -> 31 Mar, bukan 28 Mar. Lihat _hari_asal.
    """
    if pengulangan not in PENGULANGAN:
        raise ValueError(
            f"Pengulangan harus salah satu dari {', '.join(PENGULANGAN)}: {pengulangan!r}"
        )
    asal = datetime.strptime(deadline, TIME_FORMAT)
    langkah = 1
    while True:
        if pengulangan == "bulanan":
            berikut = _tambah_bulan(asal, langkah, hari_asal or asal.day)
        else:
            berikut = asal + timedelta(days=langkah * (1 if pengulangan == "harian" else 7))
        if berikut > sekarang:
            return berikut.strftime(TIME_FORMAT)
        langkah += 1


def _hari_asal(conn: sqlite3.Connection, task_id: int) -> int:
    """Tanggal (1-31) yang dituju task bulanan, dibaca dari rantai dari_task_id (#176).

    Deadline di hari terakhir bulan bisa berarti tanggal aslinya lebih besar tapi bulannya
    pendek (31 Jan -> 28 Feb), jadi task sebelumnya ikut dilihat. Deadline di tanggal lain
    tidak mungkin hasil pemendekan, termasuk yang diubah lewat Ubah task: berhenti di situ.
    """
    hari = 0
    while task_id is not None:
        t = conn.execute(
            "SELECT deadline, pengulangan, dari_task_id FROM task WHERE id = ?", (task_id,)
        ).fetchone()
        if t is None or t["deadline"] is None or t["pengulangan"] != "bulanan":
            break
        deadline = datetime.strptime(t["deadline"], TIME_FORMAT)
        hari = max(hari, deadline.day)
        if deadline.day != _hari_terakhir(deadline):
            break
        task_id = t["dari_task_id"]
    return hari


# --- area ---

def add_area(conn: sqlite3.Connection, name: str) -> int:
    """Tambah area; nama harus unik tanpa membedakan huruf besar-kecil.

    Spasi di awal dan akhir dibuang sebelum disimpan. Mengembalikan id area baru.
    """
    # `with conn:` menyimpan (commit) jika blok selesai, atau membatalkan (rollback)
    # jika ada error, sehingga transaksi tidak pernah dibiarkan terbuka.
    with conn:
        return _sisipkan_area(conn, name)


def _sisipkan_area(conn: sqlite3.Connection, name: str) -> int:
    """Validasi dan INSERT area TANPA commit; pemanggil yang memegang `with conn:`."""
    name = _wajib_isi(name, "Nama area wajib diisi")
    try:
        cur = conn.execute("INSERT INTO area (name) VALUES (?)", (name,))
    except sqlite3.IntegrityError as e:
        # Pesan dipilih dari penyebab sebenarnya. Penyebab yang tidak dikenal
        # diteruskan apa adanya, bukan disamarkan dengan pesan yang keliru.
        if e.sqlite_errorname == "SQLITE_CONSTRAINT_UNIQUE":
            # Kolom name ber-COLLATE NOCASE, jadi `=` di sini juga tanpa beda huruf
            # dan menemukan nama yang sudah tersimpan, misalnya "Kuliah" untuk "kuliah".
            ada = conn.execute("SELECT name FROM area WHERE name = ?", (name,)).fetchone()
            raise ValueError(f"Area sudah ada: {ada[0] if ada else name}") from None
        raise
    return cur.lastrowid


def list_areas(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute("SELECT id, name FROM area ORDER BY name").fetchall()


# --- task ---

def add_task(
    conn: sqlite3.Connection,
    area_id: int,
    title: str,
    deadline: str | None = None,
    now: datetime | None = None,
    pengulangan: str | None = None,
) -> int:
    """Tambah task ke sebuah area. deadline opsional, format 'YYYY-MM-DD HH:MM'.

    Spasi di awal dan akhir judul dibuang sebelum disimpan. pengulangan: None (task
    biasa), 'harian', 'mingguan', atau 'bulanan'; task berulang wajib punya deadline.
    """
    with conn:
        return _sisipkan_task(conn, area_id, title, deadline, now, pengulangan)


def _sisipkan_task(
    conn: sqlite3.Connection,
    area_id: int,
    title: str,
    deadline: str | None,
    now: datetime | None,
    pengulangan: str | None = None,
    dari_task_id: int | None = None,
) -> int:
    """Validasi dan INSERT task TANPA commit; pemanggil yang memegang `with conn:`."""
    title = _wajib_isi(title, "Judul task wajib diisi")
    if deadline is not None:
        _check_format(deadline, TIME_FORMAT, "deadline", "YYYY-MM-DD HH:MM")
    _cek_pengulangan(pengulangan, deadline)
    try:
        cur = conn.execute(
            "INSERT INTO task (area_id, title, deadline, created_at, pengulangan, dari_task_id)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (area_id, title, deadline, _now_text(now), pengulangan, dari_task_id),
        )
    except sqlite3.IntegrityError as e:
        # Hanya pelanggaran foreign key yang berarti "area tidak ada". Penyebab lain
        # (misalnya area_id kosong) diteruskan apa adanya, bukan diberi pesan keliru.
        if e.sqlite_errorname == "SQLITE_CONSTRAINT_FOREIGNKEY":
            raise ValueError(f"Area tidak ditemukan: {area_id}") from None
        raise
    return cur.lastrowid


def simpan_task_baru(
    conn: sqlite3.Connection,
    teks_area: str,
    judul: str,
    teks_deadline: str | None,
    now: datetime | None = None,
    pengulangan: str | None = None,
) -> int:
    """Simpan isian form tambah task: area (lama atau baru) dan task, sekaligus.

    - teks_area yang sama dengan area lama tanpa beda huruf besar-kecil memakai area
      itu; selain itu area baru dibuat.
    - teks_deadline kosong atau hanya spasi berarti tanpa deadline (None); spasi di
      awal dan akhirnya dibuang.
    - pengulangan: lihat add_task.
    - Semua atau tidak sama sekali: jika task gagal disimpan, area baru ikut dibatalkan.

    Mengembalikan id task baru.
    """
    nama_area = _wajib_isi(teks_area, "Nama area wajib diisi")
    deadline = teks_deadline.strip() if teks_deadline is not None else ""
    # Satu `with conn:` untuk semuanya. Pembantu _sisipkan_* tidak commit sendiri,
    # jadi error di langkah mana pun membatalkan seluruh transaksi, termasuk area baru.
    with conn:
        # Kolom name ber-COLLATE NOCASE: "kuliah" menemukan "Kuliah", sama seperti UNIQUE.
        ada = conn.execute("SELECT id FROM area WHERE name = ?", (nama_area,)).fetchone()
        area_id = ada[0] if ada else _sisipkan_area(conn, nama_area)
        return _sisipkan_task(conn, area_id, judul, deadline or None, now, pengulangan)


def _pastikan_todo(conn: sqlite3.Connection, task_id: int) -> None:
    """ValueError bila task tidak ada atau sudah selesai."""
    ada = conn.execute("SELECT status FROM task WHERE id = ?", (task_id,)).fetchone()
    if ada is None:
        raise ValueError(f"Task tidak ditemukan: {task_id}")
    if ada[0] != "todo":
        raise ValueError("Task yang sudah selesai tidak bisa diubah atau dihapus")


def ubah_task(
    conn: sqlite3.Connection,
    task_id: int,
    teks_area: str,
    judul: str,
    teks_deadline: str | None,
    pengulangan: str | None = None,
) -> None:
    """Ubah area, judul, deadline, dan pengulangan task 'todo'.

    Aturannya sama dengan simpan_task_baru.

    Area lama dipakai bila namanya sama tanpa beda huruf besar-kecil, selain itu area
    baru dibuat. Deadline kosong berarti tanpa deadline. Semua atau tidak sama sekali:
    bila task tidak ditemukan atau isian salah, area baru ikut dibatalkan.
    status, created_at, dan completed_at tidak berubah. pengulangan None berarti task
    biasa; task berulang wajib punya deadline.
    """
    nama_area = _wajib_isi(teks_area, "Nama area wajib diisi")
    judul = _wajib_isi(judul, "Judul task wajib diisi")
    deadline = (teks_deadline or "").strip() or None
    if deadline is not None:
        _check_format(deadline, TIME_FORMAT, "deadline", "YYYY-MM-DD HH:MM")
    _cek_pengulangan(pengulangan, deadline)
    with conn:
        _pastikan_todo(conn, task_id)
        ada = conn.execute("SELECT id FROM area WHERE name = ?", (nama_area,)).fetchone()
        area_id = ada[0] if ada else _sisipkan_area(conn, nama_area)
        conn.execute(
            "UPDATE task SET area_id = ?, title = ?, deadline = ?, pengulangan = ?"
            " WHERE id = ?",
            (area_id, judul, deadline, pengulangan, task_id),
        )


def hapus_task(conn: sqlite3.Connection, task_id: int) -> None:
    """Hapus task 'todo'. Task selesai tetap disimpan sebagai riwayat untuk Ringkasan."""
    with conn:
        _pastikan_todo(conn, task_id)
        conn.execute("DELETE FROM task WHERE id = ?", (task_id,))


def list_tasks(conn: sqlite3.Connection, status: str | None = None) -> list[sqlite3.Row]:
    """Semua task, atau hanya yang berstatus 'todo' / 'done'."""
    if status is None:
        return conn.execute("SELECT * FROM task ORDER BY id").fetchall()
    return conn.execute("SELECT * FROM task WHERE status = ? ORDER BY id", (status,)).fetchall()


def get_nearest_task(conn: sqlite3.Connection) -> sqlite3.Row | None:
    """Task 'todo' dengan deadline paling awal; None jika tidak ada."""
    return conn.execute(
        "SELECT * FROM task WHERE status = 'todo' AND deadline IS NOT NULL "
        "ORDER BY deadline LIMIT 1"
    ).fetchone()


def list_todo_untuk_selesai(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Task 'todo' beserta nama areanya (kolom id, title, area, deadline, pengulangan).

    Urutan: deadline paling awal dulu, task tanpa deadline paling bawah, lalu menurut id.
    """
    # `deadline IS NULL` bernilai 0 untuk task berdeadline dan 1 untuk yang tidak, jadi
    # task tanpa deadline turun ke bawah (tanpa ini SQLite menaruh NULL paling atas).
    return conn.execute(
        "SELECT task.id, task.title, area.name AS area, task.deadline, task.pengulangan"
        " FROM task JOIN area ON area.id = task.area_id"
        " WHERE task.status = ?"
        " ORDER BY task.deadline IS NULL, task.deadline, task.id",
        ("todo",),
    ).fetchall()


def complete_task(conn: sqlite3.Connection, task_id: int, now: datetime | None = None) -> None:
    """Tandai task selesai dan isi completed_at. Task yang sudah done dibiarkan.

    Task berulang: dalam transaksi yang sama, task berikutnya dibuat dengan area, judul,
    dan pengulangan yang sama, dan deadline dari deadline_berikutnya.
    """
    sekarang = now or datetime.now()
    with conn:
        cur = conn.execute(
            "UPDATE task SET status = 'done', completed_at = ? WHERE id = ? AND status = 'todo'",
            (_now_text(sekarang), task_id),
        )
        if cur.rowcount == 0:
            exists = conn.execute("SELECT 1 FROM task WHERE id = ?", (task_id,)).fetchone()
            if not exists:
                raise ValueError(f"Task tidak ditemukan: {task_id}")
            return
        t = conn.execute(
            "SELECT area_id, title, deadline, pengulangan FROM task WHERE id = ?", (task_id,)
        ).fetchone()
        if t["pengulangan"] is None or t["deadline"] is None:
            return
        _sisipkan_task(
            conn,
            t["area_id"],
            t["title"],
            deadline_berikutnya(
                t["deadline"], t["pengulangan"], sekarang, _hari_asal(conn, task_id) or None
            ),
            sekarang,
            t["pengulangan"],
            dari_task_id=task_id,
        )


def list_done_untuk_dibatalkan(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Task 'done' beserta nama areanya (kolom id, title, area, completed_at).

    Yang terakhir diselesaikan paling atas, karena salah klik biasanya baru saja terjadi.
    """
    return conn.execute(
        "SELECT task.id, task.title, area.name AS area, task.completed_at"
        " FROM task JOIN area ON area.id = task.area_id"
        " WHERE task.status = ?"
        " ORDER BY task.completed_at DESC, task.id DESC",
        ("done",),
    ).fetchall()


def batalkan_selesai(conn: sqlite3.Connection, task_id: int) -> None:
    """Kembalikan task 'done' ke 'todo' dan kosongkan completed_at. Task todo dibiarkan.

    Task berulang: task berikutnya yang dibuat saat ditandai selesai ikut dihapus, selama
    belum selesai. Yang sudah selesai tetap disimpan sebagai riwayat.
    """
    with conn:
        cur = conn.execute(
            "UPDATE task SET status = 'todo', completed_at = NULL"
            " WHERE id = ? AND status = 'done'",
            (task_id,),
        )
        if cur.rowcount == 1:
            conn.execute(
                "DELETE FROM task WHERE dari_task_id = ? AND status = 'todo'", (task_id,)
            )
        if cur.rowcount == 0:
            exists = conn.execute("SELECT 1 FROM task WHERE id = ?", (task_id,)).fetchone()
            if not exists:
                raise ValueError(f"Task tidak ditemukan: {task_id}")


# --- daily_log ---

def set_daily_log(
    conn: sqlite3.Connection,
    log_date: str,
    claude_code: bool,
    github: bool,
    note: str | None = None,
) -> None:
    """Catat log sebuah tanggal ('YYYY-MM-DD'); jika sudah ada, barisnya diperbarui.

    note=None membiarkan catatan lama; note="" mengosongkannya.
    """
    _check_format(log_date, DATE_FORMAT, "log_date", "YYYY-MM-DD")
    # `with conn:` seperti di fungsi tulis lain: commit jika berhasil, rollback jika gagal
    # (misalnya database dikunci proses lain), sehingga transaksi tidak tertinggal terbuka.
    with conn:
        conn.execute(
            """
            INSERT INTO daily_log (log_date, claude_code, github, note)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(log_date) DO UPDATE SET
                claude_code = excluded.claude_code,
                github = excluded.github,
                note = COALESCE(excluded.note, daily_log.note)
            """,
            (log_date, int(claude_code), int(github), note),
        )


def get_daily_log(conn: sqlite3.Connection, log_date: str) -> sqlite3.Row | None:
    return conn.execute("SELECT * FROM daily_log WHERE log_date = ?", (log_date,)).fetchone()


# --- pencarian ---

BATAS_CARI = 100


def _pola_like(kata: str) -> str:
    """Pola LIKE yang mencari `kata` apa adanya: %, _, dan \\ tidak dianggap pola."""
    aman = kata.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{aman}%"


def cari(conn: sqlite3.Connection, kata: str | None, batas: int = BATAS_CARI) -> list[sqlite3.Row]:
    """Cari judul task, nama area, dan catatan log harian (#171), terbaru di atas.

    Kolom hasil: jenis ('task' atau 'log'), waktu (deadline task, atau waktu dibuat bila
    tanpa deadline; tanggal log), judul (judul task atau catatan log), area, status, dan
    deadline (tiga kolom terakhir NULL untuk log). Tanpa beda huruf besar-kecil untuk A-Z.
    Kata kosong atau hanya spasi: daftar kosong. Paling banyak `batas` hasil.
    """
    kata = (kata or "").strip()
    if not kata:
        return []
    pola = _pola_like(kata)
    return conn.execute(
        """
        SELECT 'task' AS jenis, COALESCE(task.deadline, task.created_at) AS waktu,
               task.title AS judul, area.name AS area, task.status AS status,
               task.deadline AS deadline
        FROM task JOIN area ON area.id = task.area_id
        WHERE task.title LIKE :pola ESCAPE '\\' OR area.name LIKE :pola ESCAPE '\\'
        UNION ALL
        SELECT 'log', log_date, note, NULL, NULL, NULL
        FROM daily_log
        WHERE note LIKE :pola ESCAPE '\\'
        ORDER BY waktu DESC, jenis DESC
        LIMIT :batas
        """,
        {"pola": pola, "batas": batas},
    ).fetchall()
