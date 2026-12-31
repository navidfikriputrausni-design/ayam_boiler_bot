from datetime import datetime
from typing import Any

ALERT_DEATH_THRESHOLD = 10
DISEASE_OPTIONS = ("Gumboro", "Cekrek", "Kepala Bengkak")

# Stub di memori (sementara sebelum disambungkan ke JSON/DB)
STATE: dict[str, Any] = {
    "kapasitas_awal": 14000,
    "sisa_populasi": 14000,
    "kematian": [],
    "kesehatan": [],
    "pakan": [],
}


def record_mortality(jumlah: int, alasan: str) -> dict[str, Any]:
    sisa_sebelumnya = STATE["sisa_populasi"]
    sisa_baru = max(0, sisa_sebelumnya - jumlah)
    rasio_persen = round((jumlah / sisa_sebelumnya) * 100, 2) if sisa_sebelumnya > 0 else 0.0
    alert_pt = jumlah > ALERT_DEATH_THRESHOLD

    entry = {
        "tanggal": datetime.now().strftime("%Y-%m-%d"),
        "jumlah": jumlah,
        "alasan": alasan,
        "rasio_persen": rasio_persen,
        "alert_pt": alert_pt,
    }
    STATE["kematian"].append(entry)
    STATE["sisa_populasi"] = sisa_baru
    return {**entry, "sisa_populasi": sisa_baru}


def record_disease(penyakit: str, umur_hari: int, tindakan_obat: str) -> dict[str, Any]:
    entry = {
        "tanggal": datetime.now().strftime("%Y-%m-%d"),
        "penyakit": penyakit,
        "umur_hari": umur_hari,
        "tindakan_obat": tindakan_obat,
    }
    STATE["kesehatan"].append(entry)
    return entry


def record_feed(umur_hari: int, jenis_pakan: str, jumlah_sak: int) -> dict[str, Any]:
    entry = {
        "tanggal": datetime.now().strftime("%Y-%m-%d"),
        "umur_hari": umur_hari,
        "jenis_pakan": jenis_pakan,
        "jumlah_sak": jumlah_sak,
    }
    STATE["pakan"].append(entry)
    return entry