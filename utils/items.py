from utils.buffs import ID_BUFFS, rarity_buff

# items.py

# Daftar item gacha: (Rarity, Nama Item, Peluang/Weight)
# Semakin tinggi rarity, semakin kecil nilai weight-nya (semakin sulit didapat)
# CATATAN: emoji item TIDAK boleh sama dengan emoji buff (⭐🌟✨⚡🚀🔥🎁),
# dan ID item TIDAK boleh sama dengan ID di ID_BUFFS (10,12,13,14,15,17,20).
POOL_HADIAH = [
    # --- COMMON (Weight: 1000) ---
    ("Common", "🗿", 1000),
    ("Common", "☕", 1000),
    ("Common", "🥛", 1000),
    ("Common", "🍞", 1000),
    ("Common", "🍎", 1000),
    ("Common", "🪵", 1000),
    ("Common", "🪨", 1000),
    ("Common", "🌿", 1000),

    # --- UNCOMMON (Weight: 600) ---
    ("Uncommon", "📑", 600),
    ("Uncommon", "🎮", 600),
    ("Uncommon", "🎒", 600),
    ("Uncommon", "🔦", 600),
    ("Uncommon", "🧭", 600),
    ("Uncommon", "🍜", 600),
    ("Uncommon", "🎧", 600),

    # --- RARE (Weight: 200) ---
    ("Rare", "🍱", 200),
    ("Rare", "🙀", 200),
    ("Rare", "🧪", 200),
    ("Rare", "🛡️", 200),
    ("Rare", "🏹", 200),
    ("Rare", "💍", 200),
    ("Rare", "📜", 200),

    # --- EPIC (Weight: 60) ---
    ("Epic", "🎸", 60),
    ("Epic", "👾", 60),
    ("Epic", "🔮", 60),
    ("Epic", "🧿", 60),
    ("Epic", "🎭", 60),
    ("Epic", "💥", 60),

    # --- LEGENDARY (Weight: 15) ---
    ("Legendary", "🗡️", 15),
    ("Legendary", "💎", 15),
    ("Legendary", "🔱", 15),
    ("Legendary", "🐉", 15),
    ("Legendary", "🌋", 15),

    # --- MYTHIC (Weight: 4) ---
    ("Mythic", "👑", 4),
    ("Mythic", "🦄", 4),
    ("Mythic", "🦅", 4),
    ("Mythic", "☄️", 4),

    # --- DIVINE (Weight: 1) ---
    ("Divine", "⚜️", 1),
    ("Divine", "👼", 1),
    ("Divine", "🌞", 1),

    # --- CELESTIAL (Weight: 0.3) ---
    ("Celestial", "🌌", 0.3),
    ("Celestial", "🪐", 0.3),
    ("Celestial", "🌠", 0.3),

    # --- COSMIC (Weight: 0.08) ---
    ("Cosmic", "🕳️", 0.08),
    ("Cosmic", "🌀", 0.08),

    # --- TRANSCENDENT (Weight: 0.02) ---
    ("Transcendent", "♾️", 0.02),
    ("Transcendent", "💠", 0.02),

    # --- SECRET (Weight: 0.005) ---
    ("Secret", "🐏", 0.005),
    ("Secret", "<:emoji_1:1539885293455409192>", 0.005),
    ("Secret", "<:emoji_2:1539903275099226135>", 0.005),

]

# Harga jual item di tas ketika di command Miu jual
HARGA_ITEM = {
    # Common
    "🗿": 10,
    "☕": 30,
    "🥛": 30,
    "🍞": 15,
    "🍎": 15,
    "🪵": 10,
    "🪨": 10,
    "🌿": 12,

    # Uncommon
    "📑": 50,
    "🎮": 50,
    "🎒": 60,
    "🔦": 55,
    "🧭": 65,
    "🍜": 50,
    "🎧": 70,

    # Rare
    "🍱": 80,
    "🙀": 80,
    "🧪": 120,
    "🛡️": 150,
    "🏹": 150,
    "💍": 180,
    "📜": 140,

    # Epic
    "🎸": 300,
    "👾": 300,
    "🔮": 450,
    "🧿": 400,
    "🎭": 380,
    "💥": 500,

    # Legendary
    "🗡️": 1000,
    "💎": 1500,
    "🔱": 1800,
    "🐉": 2000,
    "🌋": 1600,

    # Mythic
    "👑": 10000,
    "🦄": 12000,
    "🦅": 11000,
    "☄️": 15000,

    # Divine
    "⚜️": 35000,
    "👼": 40000,
    "🌞": 45000,

    # Celestial
    "🌌": 120000,
    "🪐": 135000,
    "🌠": 150000,

    # Cosmic
    "🕳️": 400000,
    "🌀": 450000,

    # Transcendent
    "♾️": 700000,
    "💠": 850000,

    # Secret
    "🐏": 1000000,
    "<:emoji_1:1539885293455409192>": 1000000,
    "<:emoji_2:1539903275099226135>": 1000000,

}

# ============================================
# MAPPING ID ITEM UNTUK REFERENSI CEPAT
# Format: "ID": "Emoji/Name"
# ============================================
ID_ITEM = {
    "1": "🗿",
    "2": "☕",
    "3": "📑",
    "4": "🍱",
    "5": "🎸",
    "6": "🗡️",
    "7": "👑",
    "8": "🐏",
    "9": "🎮",
    "11": "🥛",
    "16": "🙀",
    "18": "👾",
    "19": "<:emoji_1:1539885293455409192>",
    "21": "<:emoji_2:1539903275099226135>",
    "22": "🔦",
    "23": "🧭",
    "24": "🍜",
    "25": "🎧",
    "26": "🧪",
    "27": "🛡️",
    "28": "🏹",
    "29": "💍",
    "30": "📜",
    "31": "🔮",
    "32": "🧿",
    "33": "🎭",
    "34": "💥",
    "35": "🔱",
    "36": "🐉",
    "37": "🌋",
    "38": "🦄",
    "39": "🦅",
    "40": "☄️",
    "41": "⚜️",
    "42": "👼",
    "43": "🌞",
    "44": "🌌",
    "45": "🪐",
    "46": "🌠",
    "47": "🕳️",
    "48": "🌀",
    "49": "♾️",
    "50": "💠",
    "51": "💎",
    "52": "🍞",
    "53": "🍎",
    "54": "🪵",
    "55": "🪨",
    "56": "🌿",
    "57": "🎒",
    **ID_BUFFS
}

# ============================================
# OTOMATIS DARI DATA DI ATAS
# ============================================
NAMA_KE_ID = {v: k for k, v in ID_ITEM.items()}

# 1. Masukkan item gacha biasa ke dalam dictionary rarity
ITEM_RARITY = {item[1]: item[0] for item in POOL_HADIAH}

# 2. Tambahkan item buff ke dictionary rarity secara manual
for rarity, emoji, weight in rarity_buff:
    ITEM_RARITY[emoji] = "Spesial"

def get_item_id(item_emoji):
    return NAMA_KE_ID.get(item_emoji, None)

def get_item_emoji(item_id):
    return ID_ITEM.get(item_id, None)

def get_item_rarity(item_emoji):
    return ITEM_RARITY.get(item_emoji, "Common")

def get_item_price(item_emoji):
    return HARGA_ITEM.get(item_emoji, 0)

def get_all_items():
    return [item[1] for item in POOL_HADIAH]

def get_items_by_rarity(rarity):
    return [item[1] for item in POOL_HADIAH if item[0] == rarity]
