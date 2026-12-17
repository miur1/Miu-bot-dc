import json
import os
import shutil
from datetime import datetime, timedelta, timezone

DB_FILE = "data/database.json"
BACKUP_DIR = "data/backup"
BACKUP_FILE = os.path.join(BACKUP_DIR, "database.backup.json")  # salinan simpanan terakhir
SIMPAN_HARIAN = 7  # jumlah cadangan harian yang disimpan


def _baca(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _salin(asal, tujuan):
    """Salin file secara atomik supaya cadangan tidak pernah setengah jadi."""
    tmp = tujuan + ".tmp"
    shutil.copyfile(asal, tmp)
    os.replace(tmp, tujuan)


def _buat_cadangan():
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        _salin(DB_FILE, BACKUP_FILE)

        # Cadangan harian: dibuat sekali, pada simpanan pertama hari itu (WIB)
        tanggal = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")
        harian = os.path.join(BACKUP_DIR, f"harian-{tanggal}.json")
        if not os.path.exists(harian):
            _salin(DB_FILE, harian)
            lama = sorted(n for n in os.listdir(BACKUP_DIR)
                          if n.startswith("harian-") and n.endswith(".json"))
            for nama in lama[:-SIMPAN_HARIAN]:
                os.remove(os.path.join(BACKUP_DIR, nama))
    except OSError as e:
        print(f"[DB] Gagal membuat cadangan: {e}")


def load_data():
    """Membaca data dari file JSON"""
    if not os.path.exists(DB_FILE):
        return {}
    try:
        return _baca(DB_FILE)
    except (ValueError, OSError) as e:  # ValueError mencakup JSONDecodeError
        print(f"[DB] {DB_FILE} rusak atau gagal dibaca: {e}")

    # Amankan file yang rusak (nama dari waktu ubahnya, jadi tidak dobel)
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        rusak = os.path.join(BACKUP_DIR, f"rusak-{int(os.path.getmtime(DB_FILE))}.json")
        if not os.path.exists(rusak):
            shutil.copyfile(DB_FILE, rusak)
    except OSError as e:
        print(f"[DB] Gagal menyalin file rusak: {e}")

    try:
        data = _baca(BACKUP_FILE)
        print("[DB] Memakai data dari cadangan terakhir.")
        return data
    except (ValueError, OSError):
        print("[DB] Cadangan tidak tersedia.")
        return {}


def save_data(data):
    """Menyimpan data ke file JSON"""
    os.makedirs(os.path.dirname(DB_FILE) or ".", exist_ok=True)
    tmp = DB_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    os.replace(tmp, DB_FILE)
    _buat_cadangan()
