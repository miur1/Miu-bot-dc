# utils/xp.py
"""
Sistem XP & Level Miu.
XP hanya diberikan saat user BERINTERAKSI dengan Miu (memakai command),
bukan dari ngobrol biasa. Lihat cogs/level.py yang memanggil kasih_xp().

Modul ini juga menghormati disable per-channel dari Admin:
  - aksi "level"       -> blokir XP & naik level
  - aksi "notiflevel"  -> blokir notif naik level (XP tetap jalan)
"""
from db import load_data, save_data


# XP per command (bisa diubah sesuai selera)
XP_PER_COMMAND = {
    "gacha": 5,
    "daily": 15,
    "streak": 0,
    "quest": 10,
    "judi": 8,
    "coinflip": 8,
    "pekerja": 5,
    "sewa": 8,
    "transfer": 3,
    "tf": 3,
    "tukar": 4,
    "jual": 4,
    "pakai": 3,
    "pakai_buff": 3,
    "cek": 2,
    "tas": 1,
    "profil": 1,
    "leaderboard": 1,
    "battle": 6,
    "buy": 3,
    "shop": 1,
    "prajurit": 1,
    "team": 1,
    "equip": 1,
    "unequip": 1,
}
XP_DEFAULT = 2


def _batas(level: int) -> int:
    return level * 100


def _ambil_aksi_mati(bot, channel) -> set:
    """Ambil set aksi yang dimatikan di channel ini dari Admin cog."""
    if bot is None or channel is None:
        return set()
    admin_cog = bot.get_cog("Admin")
    if admin_cog is None:
        return set()
    return admin_cog.disabled.get(str(channel.id), set())


async def kasih_xp(bot, user, channel, jumlah: int) -> None:
    """
    Tambah XP ke user. Kalau naik level:
    - hadiah (chest + gold) SELALU diberikan
    - notif 🎉 dikirim KECUALI aksi 'notiflevel' dimatikan di channel
    Kalau aksi 'level' dimatikan, fungsi ini langsung return tanpa efek.
    """
    if jumlah <= 0 or user is None:
        return

    mati = _ambil_aksi_mati(bot, channel)
    if "level" in mati:
        return

    user_stats = load_data()
    uid = str(user.id)

    if uid not in user_stats:
        user_stats[uid] = {
            "xp": 0, "level": 1, "gold": 0,
            "inventory": [], "last_daily": 0,
        }

    user_stats[uid]["xp"] += jumlah
    pesan_naik = None

    # bisa naik >1 level sekaligus, sisa XP carry over
    while user_stats[uid]["xp"] >= _batas(user_stats[uid]["level"]):
        user_stats[uid]["xp"] -= _batas(user_stats[uid]["level"])
        user_stats[uid]["level"] += 1
        level_baru = user_stats[uid]["level"]

        jumlah_chest = min(2 * level_baru, 50)
        hadiah_gold = level_baru * 50

        user_stats[uid].setdefault("inventory", [])
        user_stats[uid]["inventory"].extend(["🎁"] * jumlah_chest)
        user_stats[uid]["gold"] += hadiah_gold

        try:
            from utils.catat import catat_dapat
            catat_dapat(user_stats[uid], ["🎁"] * jumlah_chest)
        except Exception:
            pass

        pesan_naik = (
            f"🎉 Wuih! {user.mention} naik ke **Level {level_baru}**!\n"
            f"🎁 Hadiah Level Up: **{jumlah_chest}x 🎁 Chest** & "
            f"**{hadiah_gold} Gold**! 💰"
        )

    save_data(user_stats)

    if pesan_naik and channel is not None and "notiflevel" not in mati:
        try:
            await channel.send(pesan_naik)
        except Exception:
            pass
