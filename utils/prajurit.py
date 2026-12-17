"""Data prajurit, pengaturan angka, profil pemain, dan shop harian."""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ====== ANGKA YANG BISA DIATUR ======
RARITY = {  # peluang (%), pengali stat, harga (Gold), emoji
    "Common": {"peluang": 75, "kali": 1.0, "harga": 500, "emoji": "⚪"},
    "Rare": {"peluang": 19, "kali": 1.3, "harga": 1500, "emoji": "🔵"},
    "Epic": {"peluang": 5.5, "kali": 1.7, "harga": 7500, "emoji": "🟣"},
    "Legendary": {"peluang": 0.5, "kali": 2.5, "harga": 50000, "emoji": "🟡"},
}
ROLE_EMOJI = {"Tank": "🛡️", "Fighter": "⚔️", "Mage": "🔮"}
SLOT_SHOP = 5
LEVEL_MAKS = 50
NAIK_PER_LEVEL = 0.05  # HP, ATK, DEF naik 5% per level
MAKS_TIM = 3
WIB = timezone(timedelta(hours=7))  # shop reset jam 00:00 WIB

# File pool prajurit (dibaca saat bot start / cog di-reload)
with open(Path(__file__).with_name("prajurit.json"), encoding="utf-8") as f:
    POOL = {p["kode"]: p for p in json.load(f)}


def hari_ini():
    return datetime.now(WIB).strftime("%Y-%m-%d")


def exp_butuh(level):
    """EXP untuk naik dari level ini: 100, 283, 520, 800, ..."""
    return round(100 * level ** 1.5)


def statistik(kode, level=1):
    """Stat akhir = stat dasar x pengali rarity x bonus level."""
    p = POOL[kode]
    kali = RARITY[p["rarity"]]["kali"] * (1 + NAIK_PER_LEVEL * (level - 1))
    return {**p, "level": level, **{k: round(p[k] * kali) for k in ("hp", "atk", "defense")}}


def teks(kode, level=1, exp=None):
    p = statistik(kode, level)
    hasil = (f"{RARITY[p['rarity']]['emoji']} {p['emoji']} **{p['nama']}** {ROLE_EMOJI[p['role']]} {p['role']} · {p['rarity']}\n"
             f"HP {p['hp']} · ATK {p['atk']} · DEF {p['defense']} · SPD {p['spd']}\n"
             f"{p['emoji']} *{p['jurus']}*: {p['efek']}")
    if exp is not None:
        butuh = "MAKS" if level >= LEVEL_MAKS else f"{exp}/{exp_butuh(level)}"
        hasil += f"\nLv. {level} · EXP {butuh}"
    return hasil


def level_exp(pr, uid):
    return pr.get("level", {}).get(uid, [1, 0])


def tambah_exp(pr, uid, jumlah):
    """Return level baru kalau naik level, selain itu None."""
    level, exp = level_exp(pr, uid)
    awal, exp = level, exp + jumlah
    while level < LEVEL_MAKS and exp >= exp_butuh(level):
        exp -= exp_butuh(level)
        level += 1
    pr.setdefault("level", {})[uid] = [level, 0 if level >= LEVEL_MAKS else exp]
    return level if level > awal else None


def profil(data, user_id):
    """Ambil profil pemain. Semua data fitur ini ada di user['prajurit']."""
    user = data.setdefault(str(user_id), {"xp": 0, "level": 1, "gold": 0, "inventory": [], "last_daily": None})
    user.setdefault("gold", 0)
    pr = user.setdefault("prajurit", {})
    pr.setdefault("koleksi", {})  # {"1": "kode_prajurit"}
    pr.setdefault("tim", [])      # ["1", "4"]
    pr.setdefault("nomor", 0)     # ID terakhir yang dipakai
    return user, pr


def acak_shop():
    """Pilih rarity dulu sesuai peluang, lalu pilih prajurit di rarity itu."""
    hasil = []
    nama_rarity = list(RARITY)
    bobot = [RARITY[r]["peluang"] for r in nama_rarity]
    for _ in range(SLOT_SHOP):
        rarity = random.choices(nama_rarity, weights=bobot)[0]
        hasil.append(random.choice([k for k, p in POOL.items() if p["rarity"] == rarity]))
    return hasil


def shop_pemain(pr):
    """Shop tiap pemain beda; dibuat ulang otomatis kalau sudah ganti hari."""
    shop = pr.get("shop")
    if not shop or shop["tanggal"] != hari_ini():
        shop = pr["shop"] = {"tanggal": hari_ini(), "isi": acak_shop()}
    return shop
