import json
import os

DB_FILE = "data/database.json"

def load_data():
    """Membaca data dari file JSON"""
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    """Menyimpan data ke file JSON"""
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)
