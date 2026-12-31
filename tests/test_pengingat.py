"""Kapan notifikasi deadline dikirim (#155): logika murni, tanpa Qt."""
from datetime import datetime

import pytest

from ctrlcoco.pengingat import BATAS_MENIT, Pengingat

NOW = datetime(2026, 3, 10, 9, 0)


def task(task_id=1, title="Laporan praktikum", deadline="2026-03-10 09:45"):
    return {"id": task_id, "title": title, "deadline": deadline}


def test_batas_enam_puluh_menit():
    assert BATAS_MENIT == 60


@pytest.mark.parametrize(
    "deadline, harapan",
    [
        ("2026-03-10 10:00", "Laporan praktikum: deadline 1 jam lagi."),  # sama dengan gelembung
        ("2026-03-10 09:45", "Laporan praktikum: deadline 45 menit lagi."),
        ("2026-03-10 09:01", "Laporan praktikum: deadline 1 menit lagi."),
    ],
)
def test_di_dalam_enam_puluh_menit_diingatkan(deadline, harapan):
    assert Pengingat().periksa(task(deadline=deadline), NOW) == harapan


@pytest.mark.parametrize(
    "deadline",
    [
        "2026-03-10 10:01",  # masih 61 menit
        "2026-03-11 09:00",  # besok
        "2026-03-10 09:00",  # tepat sekarang: Coco sudah bilang "sekarang"
        "2026-03-10 08:30",  # sudah lewat
    ],
)
def test_di_luar_jendela_tidak_diingatkan(deadline):
    assert Pengingat().periksa(task(deadline=deadline), NOW) is None


def test_tanpa_task_atau_tanpa_deadline_tidak_diingatkan():
    p = Pengingat()
    assert p.periksa(None, NOW) is None
    assert p.periksa(task(deadline=None), NOW) is None


def test_satu_kali_per_task():
    p = Pengingat()
    assert p.periksa(task(), NOW) is not None
    assert p.periksa(task(), NOW.replace(minute=10)) is None
    assert p.periksa(task(), NOW.replace(minute=30)) is None


def test_task_lain_tetap_diingatkan():
    p = Pengingat()
    p.periksa(task(1), NOW)
    assert p.periksa(task(2, "Kuis", "2026-03-10 09:50"), NOW) == "Kuis: deadline 50 menit lagi."


def test_deadline_diubah_boleh_diingatkan_lagi():
    p = Pengingat()
    p.periksa(task(deadline="2026-03-10 09:45"), NOW)
    assert p.periksa(task(deadline="2026-03-10 09:55"), NOW) is not None


def test_judul_panjang_dipotong():
    judul = "Laporan praktikum fisika dasar bab tujuh tentang gelombang"
    teks = Pengingat().periksa(task(title=judul), NOW)
    assert teks.startswith(judul[:39] + "…:")


# --- beberapa task sekaligus (#175) ---

def test_task_telat_tidak_menghalangi_task_lain():
    tasks = [task(1, "Telat", "2026-03-09 09:00"), task(2, "Kuis", "2026-03-10 09:50")]
    assert Pengingat().periksa_semua(tasks, NOW) == "Kuis: deadline 50 menit lagi."


def test_deadline_bersamaan_digabung_satu_notifikasi():
    p = Pengingat()
    tasks = [task(1, "Laporan"), task(2, "Kuis")]
    assert p.periksa_semua(tasks, NOW) == (
        "Laporan: deadline 45 menit lagi.\nKuis: deadline 45 menit lagi."
    )
    assert p.periksa_semua(tasks, NOW) is None  # masing-masing tetap sekali saja


def test_lebih_dari_tiga_diringkas_supaya_tidak_terpotong():
    # Teks notifikasi Windows dibatasi 255 karakter.
    tasks = [task(i, f"{i} " + "Laporan praktikum fisika dasar " * 3) for i in range(1, 6)]
    teks = Pengingat().periksa_semua(tasks, NOW)
    assert len(teks.splitlines()) == 4
    assert teks.endswith("\ndan 2 task lain.")
    assert len(teks) <= 255


def test_tanpa_task_yang_perlu_diingatkan():
    assert Pengingat().periksa_semua([], NOW) is None
    assert Pengingat().periksa_semua([task(deadline=None)], NOW) is None
