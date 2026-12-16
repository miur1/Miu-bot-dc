import discord
import re
from datetime import datetime
from discord.ext import commands
from utils.catat import catat_dapat
from db import load_data, save_data
from utils.items import POOL_HADIAH, HARGA_ITEM, ID_ITEM, ITEM_RARITY, get_item_id
from utils.time_utils import dapatkan_waktu_wib, sisa_waktu_ke_tengah_malam

TOKEN_MILESTONE_14_HARI = 100  # hadiah Token Pekerja di hari ke-14 (ubah sesukamu)


class Ekonomi(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["profile"])
    async def profil(self, ctx):
        user_stats = load_data()
        user_id = str(ctx.author.id)
        if user_id not in user_stats:
            await ctx.send("Kamu belum punya profil. Ngobrol dulu dong di sini biar dapet XP! 😝")
            return

        stats = user_stats[user_id]
        level = stats.get('level', 1)
        xp = stats.get('xp', 0)
        max_xp = level * 100
        gold = stats.get('gold', 0)
        token = stats.get('worker_token', 0)
        streak = stats.get('daily_streak', 0)
        total_daily = stats.get('total_daily', 0)
        
        streak_icon = "🔥" if streak >= 7 else "⭐" if streak >= 3 else "📅"

        # Tampilan lengkap ala leaderboard, tanpa bar XP
        teks = f"```yaml\n"
        teks += f"📊 PROFIL PENGGUNA: {ctx.author.name}\n"
        teks += f"----------------------------------------\n"
        teks += f"⭐ Level        : {level} (XP: {xp}/{max_xp})\n"
        teks += f"💰 Gold         : {gold:,}G\n"
        teks += f"🎫 Token Pekerja: {token} Token\n"
        teks += f"{streak_icon} Daily Streak : {streak} hari\n"
        teks += f"📅 Total Claim  : {total_daily} hari\n"
        teks += f"----------------------------------------\n"
        teks += f"💡 Tips: Ketik 'Miu daily' atau 'Miu pekerja'\n"
        teks += f"```"
        
        await ctx.send(teks)



    @commands.command()
    async def daily(self, ctx):
        user_stats = load_data()
        user_id = str(ctx.author.id)
        
        if user_id not in user_stats:
            user_stats[user_id] = {
                "xp": 0, 
                "level": 1, 
                "gold": 0, 
                "inventory": [], 
                "daily_streak": 0, 
                "last_daily_date": "",
                "total_daily": 0
            }

        tanggal_sekarang = dapatkan_waktu_wib().strftime("%Y-%m-%d")
        last_daily = user_stats[user_id].get("last_daily_date", "")
        
        streak = user_stats[user_id].get("daily_streak", 0)
        total_daily = user_stats[user_id].get("total_daily", 0)
        
        if last_daily == tanggal_sekarang:
            sisa_detik = sisa_waktu_ke_tengah_malam()
            jam, sisa = divmod(sisa_detik, 3600)
            await ctx.send(f"Eits, maruk! Kamu udah ambil jatah hari ini. Tunggu reset jam 12 malam ya! (Sisa: **{int(jam)} jam {int(sisa//60)} menit** lagi) ⏳")
            return

        # ===== LOGIKA STREAK =====
        pesan_reset = ""
        if last_daily:
            try:
                last_date = datetime.strptime(last_daily, "%Y-%m-%d")
                today = datetime.strptime(tanggal_sekarang, "%Y-%m-%d")
                selisih_hari = (today - last_date).days
                
                if selisih_hari == 1:
                    streak += 1
                elif selisih_hari > 1:
                    streak = 1  # hari ini tetap dihitung sebagai hari pertama streak baru
                    pesan_reset = f"💔 **STREAK RESET!** Kamu kelewat {selisih_hari - 1} hari. Streak mulai lagi dari 1. Jangan lupa daily setiap hari ya! 😢\n\n"
            except Exception:
                streak = 1
        else:
            streak = 1

        # ===== BONUS TOTAL DAILY (BUKAN STREAK) =====
        total_daily += 1
        bonus_daily = 0
        pesan_daily = ""
        milestone_bonus = ""
        
        if total_daily == 100:
            bonus_daily = 100
            pesan_daily = f"🌟 **100 HARI TOTAL DAILY!** Kamu dapat bonus **100G** tambahan! Legenda! 👑"
            user_stats[user_id]["inventory"].append("🎁")
            catat_dapat(user_stats[user_id], ["🎁"])
            user_stats[user_id]["inventory"].append("🎁")
            catat_dapat(user_stats[user_id], ["🎁"])
            milestone_bonus = "\n🎁 **BONUS MILESTONE 100 HARI!** Kamu dapat **2x 🎁 Peti Hadiah**! 🎉"
        elif total_daily == 50:
            bonus_daily = 75
            pesan_daily = f"⭐ **50 HARI TOTAL DAILY!** Kamu dapat bonus **75G** tambahan! Luar biasa! 💪"
            user_stats[user_id]["inventory"].append("🎁")
            catat_dapat(user_stats[user_id], ["🎁"])
            milestone_bonus = "\n🎁 **BONUS MILESTONE 50 HARI!** Kamu dapat **1x 🎁 Peti Hadiah**! 🎉"
        elif total_daily == 30:
            bonus_daily = 50
            pesan_daily = f"🎯 **30 HARI TOTAL DAILY!** Kamu dapat bonus **50G** tambahan! Semangat! 🔥"
            user_stats[user_id]["inventory"].append("⭐")
            catat_dapat(user_stats[user_id], ["⭐"])
            user_stats[user_id]["inventory"].append("⭐")
            catat_dapat(user_stats[user_id], ["⭐"])
            milestone_bonus = "\n🎁 **BONUS MILESTONE 30 HARI!** Kamu dapat **2x ⭐ Bintang Keberuntungan**! 🎉"
        elif total_daily == 14:
            bonus_daily = 30
            pesan_daily = f"📈 **14 HARI TOTAL DAILY!** Kamu dapat bonus **30G** tambahan! Bagus! ⭐"
            user_stats[user_id]["worker_token"] = user_stats[user_id].get("worker_token", 0) + TOKEN_MILESTONE_14_HARI
            milestone_bonus = f"\n🎁 **BONUS MILESTONE 14 HARI!** Kamu dapat **{TOKEN_MILESTONE_14_HARI} 🎫 Token Pekerja**! 🎉"
        elif total_daily == 7:
            bonus_daily = 15
            pesan_daily = f"📅 **7 HARI TOTAL DAILY!** Kamu dapat bonus **15G** tambahan! Lumayan! ✨"
            user_stats[user_id]["inventory"].append("⭐")
            catat_dapat(user_stats[user_id], ["⭐"])
            milestone_bonus = "\n🎁 **BONUS MILESTONE 7 HARI!** Kamu dapat **1x ⭐ Bintang Keberuntungan**! 🎉"
        else:
            bonus_daily = 0
            pesan_daily = ""

        # ===== TOTAL GOLD =====
        total_gold = 150 + bonus_daily
        
        # ===== SIMPAN KE DATABASE =====
        user_stats[user_id]["gold"] += total_gold
        user_stats[user_id]["last_daily_date"] = tanggal_sekarang
        user_stats[user_id]["daily_streak"] = streak
        user_stats[user_id]["total_daily"] = total_daily
        save_data(user_stats)

        # ===== KIRIM PESAN =====
        teks = pesan_reset + f"✅ **DAILY CLAIM!** {ctx.author.mention}\n"
        teks += f"💰 Dapat: **{total_gold} Gold**"
        if bonus_daily > 0:
            teks += f" (Base 150G + Bonus {bonus_daily}G)"
        teks += f"\n📅 Total Daily: **{total_daily} hari**"
        if bonus_daily > 0:
            teks += f"\n{pesan_daily}"
        teks += milestone_bonus
        teks += f"\n🔥 Streak sekarang: **{streak} hari**"
        
        # ===== BEST STREAK =====
        best_streak = user_stats[user_id].get("best_streak", 0)
        if streak > best_streak:
            user_stats[user_id]["best_streak"] = streak
            save_data(user_stats)
            teks += f"\n🏆 **RECORD BARU!** Best Streak: **{streak} hari**! 🌟"

        await ctx.send(teks)

    @commands.command()
    async def streak(self, ctx):
        user_stats = load_data()
        user_id = str(ctx.author.id)
        
        if user_id not in user_stats:
            await ctx.send("Kamu belum punya profil. Ngobrol dulu dong! 😝")
            return
            
        stats = user_stats[user_id]
        streak = stats.get("daily_streak", 0)
        best_streak = stats.get("best_streak", 0)
        total_daily = stats.get("total_daily", 0)
        last_daily = stats.get("last_daily_date", "Belum pernah claim")
        
        sisa_detik = sisa_waktu_ke_tengah_malam()
        jam, sisa = divmod(sisa_detik, 3600)
        
        if streak >= 30:
            icon = "🔥🔥🔥"
        elif streak >= 14:
            icon = "🔥🔥"
        elif streak >= 7:
            icon = "🔥"
        elif streak >= 3:
            icon = "⭐"
        else:
            icon = "📅"
            
        teks = f"📊 **Daily Streak {ctx.author.name}**\n"
        teks += f"{icon} Streak saat ini: **{streak} hari**\n"
        teks += f"🏆 Best Streak: **{best_streak} hari**\n"
        teks += f"📅 Total Daily Claim: **{total_daily} hari**\n"
        teks += f"📅 Terakhir claim: {last_daily}\n"
        teks += f"⏳ Reset dalam: **{int(jam)} jam {int(sisa//60)} menit**\n\n"
        
        milestone = [
            (7, "15G + 1 ⭐"),
            (14, f"30G + {TOKEN_MILESTONE_14_HARI} 🎫 Token"),
            (30, "50G + 2 ⭐"),
            (50, "75G + 1 🎁"),
            (100, "100G + 2 🎁"),
        ]
        berikutnya = next(((h, r) for h, r in milestone if total_daily < h), None)
        if berikutnya:
            teks += f"🎯 Milestone berikutnya: **{berikutnya[0]} hari total claim** (Bonus {berikutnya[1]}) - {berikutnya[0] - total_daily} hari lagi"
        else:
            teks += "🎉 **SEMUA MILESTONE TERCAPAI!** Kamu legenda daily! 👑"

        await ctx.send(teks)

async def setup(bot):
    await bot.add_cog(Ekonomi(bot))