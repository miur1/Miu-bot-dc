import discord
import random
from discord.ext import commands
from utils.catat import catat_dapat
from db import load_data, save_data
from datetime import datetime, timedelta, timezone

def dapatkan_waktu_wib():
    return datetime.now(timezone(timedelta(hours=7)))

def sisa_waktu_ke_tengah_malam():
    sekarang = dapatkan_waktu_wib()
    besok = sekarang + timedelta(days=1)
    tengah_malam = datetime(besok.year, besok.month, besok.day, 0, 0, 0, tzinfo=timezone(timedelta(hours=7)))
    return (tengah_malam - sekarang).total_seconds()

class Quest(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["q"])
    async def quest(self, ctx):
        user_stats = load_data()
        user_id = str(ctx.author.id)
        
        if user_id not in user_stats:
            user_stats[user_id] = {"xp": 0, "level": 1, "gold": 0, "inventory": [], "last_daily": 0}
            save_data(user_stats)

        sekarang = dapatkan_waktu_wib()
        tanggal_sekarang = sekarang.strftime("%Y-%m-%d")
        quest_data = user_stats[user_id].get("quest", {})
        
        # CEK APAKAH QUEST HARI INI BELUM ADA
        if quest_data.get("date", "") != tanggal_sekarang:
            tipe_quest = random.choice(["gacha", "bet", "transfer"])
            target_quest = random.randint(3, 5)
            user_stats[user_id]["quest"] = {
                "date": tanggal_sekarang, 
                "type": tipe_quest, 
                "target": target_quest, 
                "progress": 0, 
                "completed": False
            }
            save_data(user_stats)
            
            nama_tugas = {
                "gacha": "🎲 Gacha", 
                "bet": "🪙 Main Judi Koin", 
                "transfer": "💸 Transfer Gold"
            }[tipe_quest]
            
            await ctx.send(f"📜 **QUEST HARI INI BARU AJA DIBERIKAN!**\n\nTugasmu: **{nama_tugas} sebanyak {target_quest} kali!**\nProgress: 0/{target_quest}\n\n*Ketik `Miu quest` lagi nanti buat ngecek progress atau ngambil hadiah kalau tugasnya udah selesai!*")
            return

        # CEK APAKAH QUEST SUDAH SELESAI
        if quest_data.get("completed", False):
            sisa_detik = sisa_waktu_ke_tengah_malam()
            jam, sisa = divmod(sisa_detik, 3600)
            await ctx.send(f"✅ Kamu udah nyelesaiin quest hari ini dan dapet hadiahnya! Balik lagi besok ya. (Sisa waktu reset: **{int(jam)} jam {int(sisa//60)} menit** lagi) ⏳")
            return

        # CEK PROGRESS QUEST
        tipe = quest_data.get("type", "")
        target = quest_data.get("target", 0)
        progress = quest_data.get("progress", 0)
        
        nama_tugas = {
            "gacha": "🎲 Gacha", 
            "bet": "🪙 Main Judi Koin", 
            "transfer": "💸 Transfer Gold"
        }.get(tipe, "❓ Unknown")

                # APAKAH QUEST SUDAH SELESAI?
        if progress >= target:
            user_stats[user_id]["quest"]["completed"] = True
            
            # KASIH HADIAH CHEST (🎁)
            if "inventory" not in user_stats[user_id]:
                user_stats[user_id]["inventory"] = []
            user_stats[user_id]["inventory"].append("🎁")
            catat_dapat(user_stats[user_id], ["🎁"])
            
            save_data(user_stats)
            
            await ctx.send(f"🎯 **YAY! QUEST SELESAI!**\n{ctx.author.mention} berhasil menyelesaikan tugas **{nama_tugas} ({progress}/{target})**!\n\n🎁 Kamu mendapatkan **1x 🎁 Peti Hadiah Buff**!\n*Ketik `Miu pakai 20` untuk membuka petinya dan dapatkan buff acak!* ✨")
        else:
            await ctx.send(f"📝 **QUEST SEDANG BERJALAN...**\n\nTugasmu: **{nama_tugas}**\nProgress saat ini: **{progress}/{target}**\n\nAyo selesaikan biar dapet 🎁 (Peti Hadiah)! Semangat! 💪")

async def setup(bot):
    await bot.add_cog(Quest(bot))