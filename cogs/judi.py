import discord
import random
import asyncio
from discord.ext import commands
from db import load_data, save_data
from datetime import datetime, timedelta, timezone

def dapatkan_waktu_wib():
    return datetime.now(timezone(timedelta(hours=7)))

class TombolJudi(discord.ui.View):
    def __init__(self, ctx, taruhan):
        super().__init__(timeout=300.0)  # 5 MENIT = 300 DETIK
        self.ctx = ctx
        self.taruhan = taruhan
        self.multiplier = 2
        self.ronde = 1
        self.is_active = True
        self.sedang_putar = False  # kunci supaya tombol tidak bisa diklik dobel
        self.message = None

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if not self.is_active:
            await interaction.response.send_message("⏰ Meja judi ini sudah kadaluarsa! Buat baru ya.", ephemeral=True)
            return False
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("Woy ini bukan mejamu! Bikin meja sendiri sana. 🤬", ephemeral=True)
            return False
        return True

    async def proses_tebakan(self, interaction: discord.Interaction, tebakan_user: str):
        if not self.is_active:
            return await interaction.response.send_message("⏰ Meja sudah tidak aktif!", ephemeral=True)
        if self.sedang_putar:
            return await interaction.response.defer()
        self.sedang_putar = True
            
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(
            content=f"🪙 **KOIN SEDANG BERPUTAR...** 🌀\n\n{self.ctx.author.mention} bertaruh untuk **{tebakan_user.upper()}**!\n*Deg-degan nggak tuh...*",
            view=self
        )
        await asyncio.sleep(2)

        # Peluang menang berlaku untuk tebakan apa pun (head maupun tail)
        peluang_menang = max(10, 50 - ((self.multiplier / 2) * 10))
        sisi_lain = "tail" if tebakan_user == "head" else "head"
        hasil_koin = random.choices([tebakan_user, sisi_lain], weights=[peluang_menang, 100 - peluang_menang], k=1)[0]
        
        if tebakan_user == hasil_koin:
            pot_uang = self.taruhan * self.multiplier
            if self.multiplier >= 10:
                # JACKPOT MAX
                self.is_active = False
                user_stats = load_data()
                user_id = str(self.ctx.author.id)
                user_stats[user_id]["gold"] += pot_uang
                save_data(user_stats)
                await interaction.edit_original_response(
                    content=f"🔥 **JACKPOT MAKSIMAL (x10)!!!** 🔥\n\nHasilnya: **{hasil_koin.upper()}**!\nUang sebesar **{pot_uang}G** otomatis dimasukkan ke dompetmu! 🤑",
                    view=self
                )
                self.stop()
                # Hapus dari session aktif
                if self.ctx.author.id in self.ctx.bot.active_judi:
                    del self.ctx.bot.active_judi[self.ctx.author.id]
            else:
                self.ronde += 1
                self.multiplier += 2
                self.children[0].disabled = False
                self.children[1].disabled = False
                self.children[2].disabled = False
                self.children[0].label = f"Head (x{self.multiplier})"
                self.children[1].label = f"Tail (x{self.multiplier})"
                self.sedang_putar = False
                await interaction.edit_original_response(
                    content=f"✅ **BENAR! KOIN JATUH DI {hasil_koin.upper()}!** 🎉\n\nPot uang di meja: **{pot_uang}G**\n\nMau lanjut tebak atau Tarik Saldo aja?",
                    view=self
                )
        else:
            # KALAH
            self.is_active = False
            await interaction.edit_original_response(
                content=f"💀 **RUNGKAD! KOIN JATUH DI {hasil_koin.upper()}!**\n\nTebakanmu salah! Taruhan ditarik bandar! 💸",
                view=self
            )
            self.stop()
            # Hapus dari session aktif
            if self.ctx.author.id in self.ctx.bot.active_judi:
                del self.ctx.bot.active_judi[self.ctx.author.id]

    @discord.ui.button(label="Head (x2)", style=discord.ButtonStyle.primary, emoji="🗣️")
    async def tombol_head(self, interaction, button):
        await self.proses_tebakan(interaction, "head")

    @discord.ui.button(label="Tail (x2)", style=discord.ButtonStyle.primary, emoji="🦅")
    async def tombol_tail(self, interaction, button):
        await self.proses_tebakan(interaction, "tail")

    @discord.ui.button(label="Tarik Saldo", style=discord.ButtonStyle.success, emoji="💰")
    async def tombol_tarik(self, interaction, button):
        if not self.is_active:
            return await interaction.response.send_message("⏰ Meja sudah tidak aktif!", ephemeral=True)
        if self.sedang_putar:
            return await interaction.response.defer()
            
        if self.ronde == 1:
            return await interaction.response.send_message("Belum nebak masa mau ditarik uangnya! 🤨", ephemeral=True)
        
        self.is_active = False
        user_stats = load_data()
        user_id = str(self.ctx.author.id)
        pot_uang = self.taruhan * (self.multiplier - 2) 
        user_stats[user_id]["gold"] += pot_uang
        save_data(user_stats)
        
        for child in self.children:
            child.disabled = True
        
        await interaction.response.edit_message(
            content=f"✅ **CARI AMAN!**\n\n{self.ctx.author.mention} membawa kabur **{pot_uang}G**! Saldo: **{user_stats[user_id]['gold']}G** 🤑",
            view=self
        )
        self.stop()
        # Hapus dari session aktif
        if self.ctx.author.id in self.ctx.bot.active_judi:
            del self.ctx.bot.active_judi[self.ctx.author.id]
        
    async def on_timeout(self):
        """Auto-cancel setelah 5 menit tidak ada respon"""
        if not self.is_active:
            return
            
        self.is_active = False
        
        # KEMBALIKAN UANG SETENGAH (PENALT KARENA DIAM)
        user_stats = load_data()
        user_id = str(self.ctx.author.id)
        
        if self.ronde == 1:
            # Belum main sama sekali, refund full
            uang_kembali = self.taruhan
            alasan = "Kamu belum mulai main, uang dikembalikan full! 😊"
        else:
            # Sudah main, kena penalty 50%
            uang_kembali = self.taruhan // 2
            alasan = "Kamu main setengah jalan dan diem 5 menit, uang dikembalikan 50%! 😅"
        
        user_stats[user_id]["gold"] += uang_kembali
        save_data(user_stats)
        
        for child in self.children:
            child.disabled = True
            
        try:
            await self.message.edit(
                content=f"⏱️ **WAKTU HABIS! (5 Menit)**\n\n"
                       f"{alasan}\n"
                       f"Uang dikembalikan: **{uang_kembali}G**\n"
                       f"Saldo sekarang: **{user_stats[user_id]['gold']}G** 💰",
                view=self
            )
        except:
            pass
            
        # Hapus dari session aktif
        if self.ctx.author.id in self.ctx.bot.active_judi:
            del self.ctx.bot.active_judi[self.ctx.author.id]

class Judi(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.active_judi = {}  # Untuk tracking user yang sedang judi

    @commands.command(aliases=["judi", "bet", "gamble"])
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def coinflip(self, ctx, taruhan: str = None):
        user_stats = load_data()
        user_id = str(ctx.author.id)

        # CEK APAKAH USER SEDANG JUDI
        if ctx.author.id in self.bot.active_judi:
            return await ctx.send("⏳ **Waduh!** Kamu masih punya meja judi yang belum selesai!\nSelesaikan dulu atau tunggu 5 menit auto-cancel. 🎰")

        if user_id not in user_stats:
            return await ctx.send("Kamu belum punya profil. Ngobrol dulu dong! 😝")
        if not taruhan:
            return await ctx.send("Masukin jumlah taruhannya! Contoh: `Miu judi 100` 🧐")

        saldo_sekarang = user_stats[user_id].get("gold", 0)
        if saldo_sekarang <= 0:
            return await ctx.send("Yee miskin! Saldo kamu 0, gacha dulu sana! 🤣")

        try:
            if taruhan.lower() in ["all", "semua"]:
                jumlah_taruhan = min(saldo_sekarang, 100000)
            else:
                jumlah_taruhan = int(taruhan)
        except ValueError:
            return await ctx.send("Pakai angka dong! 😵")

        if jumlah_taruhan > 100000:
            return await ctx.send("Bandar bisa bangkrut! Maksimal taruhan **100.000 Gold** ya! 🛑")
        if jumlah_taruhan <= 0 or jumlah_taruhan > saldo_sekarang:
            return await ctx.send(f"Saldo ga valid! Gold kamu: **{saldo_sekarang}G**. 😝")

        # KURANGI SALDO
        user_stats[user_id]["gold"] -= jumlah_taruhan
        save_data(user_stats)
        
        # ===== LOGIKA QUEST UNTUK BET =====
        try:
            tanggal_sekarang = dapatkan_waktu_wib().strftime("%Y-%m-%d")
            quest_data = user_stats[user_id].get("quest", {})
            if quest_data.get("date") == tanggal_sekarang and not quest_data.get("completed") and quest_data.get("type") == "bet":
                user_stats[user_id]["quest"]["progress"] = user_stats[user_id]["quest"].get("progress", 0) + 1
                save_data(user_stats)
        except Exception as e:
            print(f"Error quest di judi: {e}")
        # ===== SAMPAI SINI =====
        
        # TANDAI USER SEDANG JUDI
        self.bot.active_judi[ctx.author.id] = True
        
        # BUAT VIEW JUDI
        view = TombolJudi(ctx, jumlah_taruhan)
        pesan = await ctx.send(
            f"🎰 **JUDI KOIN DIMULAI!** 🎰\n\n"
            f"Taruhan: **{jumlah_taruhan}G**\n"
            f"Silakan pilih koin bakal jatuh di mana?\n\n"
            f"⏰ **Waktu: 5 Menit** (Auto-cancel jika tidak respon)",
            view=view
        )
        view.message = pesan

    @coinflip.error
    async def coinflip_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            msg = await ctx.send(f"Sabar woy! Kasih bandarnya nafas **{error.retry_after:.1f} detik** lagi. 🥵")
            await asyncio.sleep(error.retry_after)
            try:
                await msg.delete()
            except:
                pass

async def setup(bot):
    await bot.add_cog(Judi(bot))
