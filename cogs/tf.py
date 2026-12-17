import discord
from datetime import datetime, timedelta, timezone
from discord.ext import commands
from db import load_data, save_data

# Fungsi waktu wajib ada supaya dapatkan_waktu_wib() tidak error
def dapatkan_waktu_wib():
    return datetime.now(timezone(timedelta(hours=7)))

class tf(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["tf", "kirim", "bagi"])
    async def transfer(self, ctx, member: discord.Member = None, jumlah: int = None):
        if not member or not jumlah: return await ctx.send("Eh, cara pakenya salah! Ketik yang bener dong: `Miu tf @teman jumlahnya`. Contoh: `Miu tf @teman 100` 🧐")
        if jumlah <= 0: return await ctx.send("Yee pelit! Masa transfernya nol atau minus, yang bener aja! 🙄")
        if member.id == ctx.author.id: return await ctx.send("Ngapain transfer ke diri sendiri? Aneh deh kamu! 🤣")
        if member.bot: return await ctx.send("Nggak usah transfer ke bot! Kita nggak butuh uang buat belanja 😝")

        user_stats = load_data()
        sender_id = str(ctx.author.id)
        if sender_id not in user_stats or user_stats[sender_id].get("gold", 0) < jumlah:
            return await ctx.send(f"Waduh, saldo kamu nggak cukup! Gold kamu cuma **{user_stats.get(sender_id, {}).get('gold', 0)}G**. Jangan sok kaya deh! 😝")

        receiver_id = str(member.id)
        if receiver_id not in user_stats:
            user_stats[receiver_id] = {"xp": 0, "level": 1, "gold": 0, "inventory": [], "last_daily": 0}

        user_stats[sender_id]["gold"] -= jumlah
        user_stats[receiver_id]["gold"] += jumlah
        
        tanggal_sekarang = dapatkan_waktu_wib().strftime("%Y-%m-%d")
        quest_data = user_stats[sender_id].get("quest", {})
        if quest_data.get("date") == tanggal_sekarang and not quest_data.get("completed") and quest_data.get("type") == "transfer":
            user_stats[sender_id]["quest"]["progress"] = user_stats[sender_id]["quest"].get("progress", 0) + 1
        save_data(user_stats)
        await ctx.send(f"💸 **WUSHHH!** {ctx.author.mention} berbaik hati mentransfer **{jumlah} Gold** ke {member.mention}! Sisa Gold kamu sekarang: **{user_stats[sender_id]['gold']}G**. Makasih orang baik~ ✨")

async def setup(bot):
    await bot.add_cog(tf(bot))
