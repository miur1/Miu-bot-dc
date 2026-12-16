# cogs/level.py
"""
Listener leveling.
Menjalankan kasih_xp() setiap kali command Miu sukses dipakai user.
Tidak menggunakan on_message, jadi ngobrol biasa tidak dapat XP.

Cek disable per-channel (level / notiflevel) ditangani di utils/xp.py.
"""
from discord.ext import commands
from utils.xp import kasih_xp, XP_PER_COMMAND, XP_DEFAULT


# Command yang TIDAK memberi XP (admin, read-only, non-gameplay)
COMMAND_TANPA_XP = {
    "help", "commands", "ping", "p",
    "prefix", "hapus",
    "disable", "enable",
    "givegold", "giveitem",
    "streak",
}


class LevelSystem(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_command_completion(self, ctx):
        if ctx.command is None:
            return
        nama = ctx.command.name
        if nama in COMMAND_TANPA_XP:
            return

        jumlah = XP_PER_COMMAND.get(nama, XP_DEFAULT)
        if jumlah <= 0:
            return

        await kasih_xp(self.bot, ctx.author, ctx.channel, jumlah)


async def setup(bot):
    await bot.add_cog(LevelSystem(bot))