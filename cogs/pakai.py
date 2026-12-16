import discord
import random
from discord.ext import commands
from utils.catat import catat_dapat
from db import load_data, save_data
from utils.buffs import EFEK_BUFF, ID_BUFFS

class PakaiBuff(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # 'jumlah' boleh angka atau "all" (pakai semua yang dimiliki)
    @commands.command(aliases=["use", "pakai"])
    async def pakai_buff(self, ctx, item_id: str = None, jumlah: str = "1"):
        pakai_semua = jumlah.strip().lower() == "all"
        if not pakai_semua:
            if not jumlah.strip().isdigit():
                return await ctx.send("Jumlahnya harus angka atau `all`! Contoh: `Miu use 20 5` atau `Miu use 20 all` 😝")
            jumlah = int(jumlah)
            if jumlah < 1:
                return await ctx.send("Jumlahnya harus minimal 1 dong! 😝")

        user_stats = load_data()
        user_id = str(ctx.author.id)

        if user_id not in user_stats or not user_stats[user_id].get("inventory"):
            return await ctx.send("Tas kamu aja kosong, mau pakai apaan? 😝")

        if not item_id or item_id.strip().lower() == "all":
            return await ctx.send("Sebutin ID itemnya! Contoh: `Miu pakai 20` (1 peti), `Miu pakai 20 5` (5 peti), atau `Miu pakai 20 all` (buka semua peti) 🎁")

        item_emoji = ID_BUFFS.get(item_id, item_id)

        jumlah_di_tas = user_stats[user_id]["inventory"].count(item_emoji)

        # "all" = semua yang ada di tas
        if pakai_semua:
            if jumlah_di_tas < 1:
                return await ctx.send(f"Kamu nggak punya **{item_emoji}** di tas buat dipakai! 🙄")
            jumlah = jumlah_di_tas

        # Cek apakah item yang dimiliki cukup dengan jumlah yang mau dipakai
        if jumlah_di_tas < jumlah:
            return await ctx.send(f"Kamu cuma punya **{jumlah_di_tas}x {item_emoji}**, nggak cukup buat pakai **{jumlah}x** sekaligus! 🙄")

        # ----------------------------------------------------
        # LOGIKA KHUSUS MEMBUKA BANYAK PETI (🎁) SEKALIGUS
        # ----------------------------------------------------
        if item_emoji == "🎁":
            # Hapus Peti dari inventory sesuai jumlah
            for _ in range(jumlah):
                user_stats[user_id]["inventory"].remove("🎁")
            
            # PENGHAPUS JEJAK: Kalau peti udah habis (0), hapus dari history tas
            if "🎁" not in user_stats[user_id]["inventory"]:
                if "history_tas" in user_stats[user_id] and "🎁" in user_stats[user_id]["history_tas"]:
                    user_stats[user_id]["history_tas"].remove("🎁")

            # FILTER AMAN: Hanya ambil item yang punya nilai "chance" di EFEK_BUFF
            daftar_buff = [b for b in EFEK_BUFF.keys() if "chance" in EFEK_BUFF[b]]
            bobot_chance = [EFEK_BUFF[b]["chance"] for b in daftar_buff]

            # Random item berdasarkan chance dan LANGSUNG dikali sesuai jumlah
            hasil_gacha = random.choices(daftar_buff, weights=bobot_chance, k=jumlah)
            
            # Masukkan semua item hasil gacha peti ke tas user sekaligus (pakai extend)
            user_stats[user_id]["inventory"].extend(hasil_gacha)
            catat_dapat(user_stats[user_id], hasil_gacha)
            save_data(user_stats)

            # Buat rekap / hitung ringkasan hasil hadiah
            rekap = {}
            for item in hasil_gacha:
                rekap[item] = rekap.get(item, 0) + 1
            
            # Susun teks hadiah ke bawah
            teks_hadiah = "\n".join([f"• **{jml}x {ikon} {EFEK_BUFF[ikon]['nama']}**" for ikon, jml in rekap.items()])

            return await ctx.send(
                f"📦 **{ctx.author.mention} membuka {jumlah}x Peti Hadiah (🎁)...**\n"
                f"Krieet... *Buka peti bertubi-tubi*\n\n"
                f"🎉 **Hasil yang kamu dapatkan:**\n"
                f"{teks_hadiah}\n\n"
                f"Semua item telah dimasukkan ke dalam tasmu! 🎒"
            )

        # ----------------------------------------------------
        # LOGIKA MEMAKAI ITEM BUFF (⭐, 🌟, ✨, ⚡, 🚀, 🔥)
        # ----------------------------------------------------
        if item_emoji in EFEK_BUFF:
            # Batasi pemakaian buff maksimal 1 per pakai
            if jumlah > 1:
                return await ctx.send("Item buff cuma bisa dipakai satu per satu ya, biar sisa kuota tarikannya nggak error! 🛑")

            data_buff = EFEK_BUFF[item_emoji]
            tipe = data_buff["tipe"]
            nama_buff = data_buff["nama"]

            # --- BUFF MULTIPLIER (lebih banyak hasil) ---
            if tipe == "multiplier":
                buff_sekarang = user_stats[user_id].get("buff_gacha", 0)
                if buff_sekarang > 0:
                    multiplier_aktif = user_stats[user_id].get("buff_multiplier", 2)
                    return await ctx.send(f"⚠️ Eits! Kamu masih punya **{buff_sekarang}x tarikan** Multiplier (x{multiplier_aktif}) yang aktif! Habisin dulu ya! 🛑")

                durasi = data_buff["durasi_pakai"]
                user_stats[user_id]["buff_gacha"] = durasi
                user_stats[user_id]["buff_multiplier"] = data_buff["multiplier"]
                pesan_efek = f"⚡ **BUFF MULTIPLIER x{data_buff['multiplier']} AKTIF:** Hasil gachamu dilipatgandakan **{data_buff['multiplier']}x** untuk **{durasi}x tarikan** ke depan! 🎰"

            # --- BUFF LUCK (naik sedikit) ---
            elif tipe == "luck_boost":
                sisa_luck = user_stats[user_id].get("buff_luck_sisa", 0)
                if sisa_luck > 0:
                    tier_aktif = user_stats[user_id].get("buff_luck_tier", 1)
                    return await ctx.send(f"⚠️ Hadeh! Buff Luck (Tier {tier_aktif}) kamu masih nyala buat **{sisa_luck}x tarikan** lagi! Habisin dulu! 🛑")

                durasi = data_buff["durasi_pakai"]
                user_stats[user_id]["buff_luck_sisa"] = durasi
                user_stats[user_id]["buff_luck_tier"] = data_buff["tier"]
                user_stats[user_id]["buff_luck_kuat"] = data_buff["kekuatan"]
                pesan_efek = f"✨ **LUCK BOOST TIER {data_buff['tier']} AKTIF:** Peluang item langka naik sedikit selama **{durasi}x tarikan** ke depan! 🍀"

            else:
                pesan_efek = "Efek ajaib berhasil diaktifkan!"

            # Hapus item buff dari tas
            user_stats[user_id]["inventory"].remove(item_emoji)

            # PENGHAPUS JEJAK: Kalau item buff udah habis (0), hapus dari history tas
            if item_emoji not in user_stats[user_id]["inventory"]:
                if "history_tas" in user_stats[user_id] and item_emoji in user_stats[user_id]["history_tas"]:
                    user_stats[user_id]["history_tas"].remove(item_emoji)

            save_data(user_stats)

            await ctx.send(f"🌟 **WOOSH!** {ctx.author.mention} memakai **1x {item_emoji} {nama_buff}**!\n\n{pesan_efek}")
            return

        await ctx.send(f"Barang **{item_emoji}** ini nggak punya efek apa-apa kalau dipakai! 😅")

async def setup(bot):
    await bot.add_cog(PakaiBuff(bot))
