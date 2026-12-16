import discord
import time
import random
import asyncio
from discord.ext import commands
from db import load_data, save_data
from utils.items import POOL_HADIAH
from utils.catat import catat_dapat
from datetime import datetime, timedelta, timezone
from utils.buffs import EFEK_BUFF, RARITY_LANGKAH, KEKUATAN_TIER_LAMA, MULTIPLIER_MAKS

def dapatkan_waktu_wib():
    return datetime.now(timezone(timedelta(hours=7)))

def sisa_waktu_ke_tengah_malam():
    sekarang = dapatkan_waktu_wib()
    besok = sekarang + timedelta(days=1)
    tengah_malam = datetime(besok.year, besok.month, besok.day, 0, 0, 0, tzinfo=timezone(timedelta(hours=7)))
    return (tengah_malam - sekarang).total_seconds()

class Gacha(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["gc", "g"])
    async def gacha(self, ctx):
        user_stats = load_data()
        user_id = str(ctx.author.id)
        harga_gacha = 20

        if user_id not in user_stats or user_stats[user_id].get("gold", 0) < harga_gacha:
            return await ctx.send(f"Yee, miskin! Gold kamu kurang. Butuh **{harga_gacha} Gold** buat gacha. Ketik `Miu daily` dulu sana! 😝")

        sekarang = time.time()
        waktu_terakhir = user_stats[user_id].get("last_gacha", 0)
        cooldown = 7

        if waktu_terakhir > 0 and (sekarang - waktu_terakhir) < cooldown:
            sisa_waktu = int(cooldown - (sekarang - waktu_terakhir))
            msg = await ctx.send(f"⏳ Jangan gacha mulu oi!!\nTunggu **{sisa_waktu} detik** lagi.")
            while sisa_waktu > 0:
                await asyncio.sleep(1)
                sisa_waktu -= 1
                try: await msg.edit(content=f"⏳ Jangan gacha mulu oi!\nTunggu **{sisa_waktu} detik** lagi.")
                except discord.NotFound: return
            try: await msg.delete()
            except discord.NotFound: pass
            return

        user_stats[user_id]["gold"] -= harga_gacha
        user_stats[user_id]["last_gacha"] = sekarang
        
        tanggal_sekarang = dapatkan_waktu_wib().strftime("%Y-%m-%d")
        quest_data = user_stats[user_id].get("quest", {})
        if quest_data.get("date") == tanggal_sekarang and not quest_data.get("completed") and quest_data.get("type") == "gacha":
            user_stats[user_id]["quest"]["progress"] += 1
            save_data(user_stats)

        # --- AMBIL DATA BUFF DARI USER (multiplier + luck bisa di-combo) ---
        sisa_buff_multi = user_stats[user_id].get("buff_gacha", 0)
        multiplier_angka = min(user_stats[user_id].get("buff_multiplier", 2), MULTIPLIER_MAKS)

        sisa_buff_luck = user_stats[user_id].get("buff_luck_sisa", 0)
        tier_luck = user_stats[user_id].get("buff_luck_tier", 1)
        # buff luck lama tidak punya "buff_luck_kuat" -> pakai kekuatan sesuai tier
        kekuatan_luck = user_stats[user_id].get("buff_luck_kuat", KEKUATAN_TIER_LAMA.get(tier_luck, 0.005))

        # --- SETUP PELUANG ASLI ---
        daftar_item = [item[1] for item in POOL_HADIAH]
        peluang = [item[2] for item in POOL_HADIAH]
        rarity_item = [item[0] for item in POOL_HADIAH]

        # --- SUNTIKAN SISTEM LUCK (naik sedikit, makin tinggi rarity makin naik sedikit) ---
        # Selalu dihitung dari bobot asli, jadi tidak menumpuk antar tarikan.
        if sisa_buff_luck > 0:
            peluang = [p * (1 + kekuatan_luck * RARITY_LANGKAH.get(r, 0)) for r, p in zip(rarity_item, peluang)]
            user_stats[user_id]["buff_luck_sisa"] -= 1

        # --- SISTEM MULTIPLIER (GANDA) ---
        if sisa_buff_multi > 0:
            hasil_gacha = random.choices(daftar_item, weights=peluang, k=multiplier_angka)
            user_stats[user_id]["inventory"].extend(hasil_gacha)
            catat_dapat(user_stats[user_id], hasil_gacha)
            user_stats[user_id]["buff_gacha"] -= 1
            tampilan_item = " ".join(hasil_gacha)
        else:
            hasil_gacha = random.choices(daftar_item, weights=peluang, k=1)
            user_stats[user_id]["inventory"].extend(hasil_gacha)
            catat_dapat(user_stats[user_id], hasil_gacha)
            tampilan_item = f"{hasil_gacha[0]}"

        save_data(user_stats)

        # --- FORMAT RINGKASAN BUFF AKTIF DI BAWAH ---
        info_buff_list = []

        sisa_m_baru = user_stats[user_id].get("buff_gacha", 0)
        if sisa_m_baru > 0:
            multi_val = min(user_stats[user_id].get("buff_multiplier", 2), MULTIPLIER_MAKS)
            ikon_m = "⚡" if multi_val == 2 else "🚀" if multi_val == 3 else "🔥"
            info_buff_list.append(f"{ikon_m} ({sisa_m_baru}x)")

        sisa_l_baru = user_stats[user_id].get("buff_luck_sisa", 0)
        if sisa_l_baru > 0:
            ikon_l = "⭐" if tier_luck == 1 else "🌟" if tier_luck == 2 else "✨"
            info_buff_list.append(f"{ikon_l} ({sisa_l_baru}x)")

        # Susun pesan akhir
        pesan_akhir = f"🎰 {ctx.author.mention} menarik tuas gacha...\nKamu mendapatkan: {tampilan_item}"

        if info_buff_list:
            pesan_akhir += f"\n\nActive Buff: " + " ".join(info_buff_list)

        await ctx.send(pesan_akhir)

async def setup(bot):
    await bot.add_cog(Gacha(bot))
