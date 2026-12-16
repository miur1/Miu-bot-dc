# utils/buffs.py

# ==========================================
# 1. TEMPAT SETTING DATA BUFF
# ==========================================
# Ada 2 jenis buff yang BISA DI-COMBO (dipakai bersamaan):
#   - "luck_boost"  (⭐🌟✨)  : menaikkan peluang item langka SEDIKIT
#   - "multiplier"  (⚡🚀🔥)  : melipatgandakan jumlah hasil gacha per tarikan
# Tiap jenis cuma 1 yang aktif sekaligus (tidak bisa menumpuk sesama jenis).
#
# Cara kerja luck: bobot peluang item Rare ke atas dikali (1 + kekuatan * langkah_rarity).
# Makin tinggi rarity item, makin besar sedikit kenaikannya. Contoh ✨ (kekuatan 0.015):
# Rare +1.5%, Epic +3%, Legendary +4.5%, Mythic +6% ... Secret +13.5%.
# Kenaikan ini TIDAK menumpuk antar tarikan (selalu dihitung dari bobot asli).
RARITY_LANGKAH = {
    "Rare": 1, "Epic": 2, "Legendary": 3, "Mythic": 4, "Divine": 5,
    "Celestial": 6, "Cosmic": 7, "Transcendent": 8, "Secret": 9,
}

# Batas maksimal pengali hasil gacha (buff lama x10 yang masih aktif ikut dibatasi)
MULTIPLIER_MAKS = 5

EFEK_BUFF = {
    # --- LUCK (naik sedikit) ---
    "⭐": {"nama": "Bintang Keberuntungan (Tier 1)", "tipe": "luck_boost", "tier": 1, "kekuatan": 0.005, "durasi_pakai": 25,  "chance": 50},
    "🌟": {"nama": "Bintang Bersinar (Tier 2)",      "tipe": "luck_boost", "tier": 2, "kekuatan": 0.010, "durasi_pakai": 50,  "chance": 25},
    "✨": {"nama": "Kilau Keajaiban (Tier 3)",       "tipe": "luck_boost", "tier": 3, "kekuatan": 0.015, "durasi_pakai": 100, "chance": 10},

    # --- MULTIPLIER (lebih banyak hasil per tarikan) ---
    "⚡": {"nama": "Petir Ganda",       "tipe": "multiplier", "multiplier": 2, "durasi_pakai": 25,  "chance": 50},  # x2
    "🚀": {"nama": "Roket Multiplier",  "tipe": "multiplier", "multiplier": 3, "durasi_pakai": 50,  "chance": 25},  # x3
    "🔥": {"nama": "Api Mega Multiplier", "tipe": "multiplier", "multiplier": 5, "durasi_pakai": 100, "chance": 10},  # x5
}

# Kekuatan luck per tier (dipakai untuk buff luck lama yang belum punya data kekuatan)
KEKUATAN_TIER_LAMA = {1: 0.005, 2: 0.010, 3: 0.015}

ID_BUFFS = {
    "10": "⭐",
    "17": "🌟",
    "12": "✨",
    "13": "⚡",
    "14": "🚀",
    "15": "🔥",
    "20": "🎁"
}

# Masukkan ke dalam pool gacha dengan rarity berbeda
rarity_buff = [
    ("spesial", "⭐", 0),
    ("spesial", "🌟", 0),
    ("spesial", "✨", 0),
    ("spesial", "⚡", 0),
    ("spesial", "🚀", 0),
    ("spesial", "🔥", 0),
    ("spesial", "🎁", 0)
]
