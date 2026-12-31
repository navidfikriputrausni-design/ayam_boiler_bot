import os
from pathlib import Path
from dotenv import load_dotenv

# Lokasi folder utama proyek (ayam_boiler_bot)
BASE_DIR = Path(__file__).resolve().parent.parent

# Muat isi file .env
load_dotenv(BASE_DIR / ".env")

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

# Ubah teks ID admin (dipisah koma) menjadi list angka
raw_admin_ids = os.getenv("ADMIN_PT_IDS", "")
ADMIN_PT_IDS = [
    int(uid.strip()) for uid in raw_admin_ids.split(",") if uid.strip().isdigit()
]

# Lokasi file database JSON sementara
DATA_FILE = Path(__file__).resolve().parent / "data_kandang.json"