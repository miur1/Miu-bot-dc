import discord
from discord.ext import commands
from discord.ui import Select, View
from db import load_data

class LeaderboardSelect(Select):
    def __init__(self, ctx, user_stats):
        self.ctx = ctx
        self.user_stats = user_stats
        
        options = [
            discord.SelectOption(
                label="💰 Gold", 
                description="Peringkat Gold terbanyak",
                emoji="💰",
                value="gold"
            ),
            discord.SelectOption(
                label="⭐ Level", 
                description="Peringkat Level tertinggi",
                emoji="⭐",
                value="level"
            ),
            discord.SelectOption(
                label="🎫 Token", 
                description="Peringkat Token Pekerja terbanyak",
                emoji="🎫",
                value="token"
            ),
            discord.SelectOption(
                label="🔥 Streak", 
                description="Peringkat Daily Streak terpanjang",
                emoji="🔥",
                value="streak"
            )
        ]
        
        super().__init__(
            placeholder="📊 Pilih kategori leaderboard...",
            min_values=1,
            max_values=1,
            options=options
        )
    
    async def callback(self, interaction: discord.Interaction):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("Woy ini bukan leaderboard kamu! Buka sendiri pake `Miu lb`! 🤬", ephemeral=True)
            return
            
        # DEFER DULU - Biar Discord tahu kita sedang proses
        await interaction.response.defer()
        
        kategori = self.values[0]
        embed = await self.buat_leaderboard(kategori)
        
        # EDIT pesan setelah selesai
        await interaction.edit_original_response(embed=embed, view=self.view)

    async def buat_leaderboard(self, kategori):
        """Buat embed leaderboard berdasarkan kategori"""
        user_stats = self.user_stats
        
        if not user_stats:
            embed = discord.Embed(
                title="📊 Leaderboard",
                description="Belum ada data pemain di database! 😅",
                color=discord.Color.red()
            )
            return embed
        
        if kategori == "gold":
            title = "💰 Papan Peringkat Gold Terbanyak"
            sorted_users = sorted(user_stats.items(), key=lambda x: x[1].get("gold", 0), reverse=True)[:10]
            nilai_key = "gold"
            satuan = "G"
            footer = "Terus aktif main, gacha, dan bekerja buat rebut posisi puncak! ✨"
            
        elif kategori == "level":
            title = "⭐ Papan Peringkat Level Tertinggi"
            sorted_users = sorted(user_stats.items(), key=lambda x: (x[1].get("level", 1), x[1].get("xp", 0)), reverse=True)[:10]
            nilai_key = "level"
            satuan = "Lvl"
            footer = "Naik level dengan rajin interaksi sama Miu! 🎮"
            
        elif kategori == "token":
            title = "🎫 Papan Peringkat Token Pekerja"
            sorted_users = sorted(user_stats.items(), key=lambda x: x[1].get("worker_token", 0), reverse=True)[:10]
            nilai_key = "worker_token"
            satuan = "Token"
            footer = "Kumpulkan Token dengan tukar item atau kerja! 👷"
            
        elif kategori == "streak":
            title = "🔥 Papan Peringkat Daily Streak Terpanjang"
            sorted_users = sorted(user_stats.items(), key=lambda x: x[1].get("daily_streak", 0), reverse=True)[:10]
            nilai_key = "daily_streak"
            satuan = "hari"
            footer = "Jangan lupa claim daily setiap hari buat pertahankan streak! 📅"
            
        else:
            embed = discord.Embed(
                title="❌ Error",
                description="Kategori tidak valid!",
                color=discord.Color.red()
            )
            return embed
        
        embed = discord.Embed(
            title=f"🏆 {title}",
            color=discord.Color.gold()
        )
        
        medali = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        
        teks = ""
        for idx, (uid, data) in enumerate(sorted_users):
            try:
                user = self.ctx.bot.get_user(int(uid))
                if not user:
                    user = await self.ctx.bot.fetch_user(int(uid))
                nama_user = user.name
            except:
                nama_user = f"User ({uid[:6]}...)"
            
            if nilai_key == "level":
                sub_val = data.get("xp", 0)
                nilai_tampil = f"Lvl {data.get('level', 1)} (XP: {sub_val})"
            elif nilai_key == "daily_streak":
                streak = data.get("daily_streak", 0)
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
                nilai_tampil = f"{icon} {streak} {satuan}"
            else:
                nilai_tampil = f"{data.get(nilai_key, 0):,} {satuan}"
            
            teks += f"{medali[idx]} **{nama_user}** — `{nilai_tampil}`\n"
        
        if not teks:
            teks = "Belum ada data untuk kategori ini! 😅"
        
        embed.description = teks
        embed.set_footer(text=footer)
        
        embed.add_field(
            name="📊 Kategori Saat Ini",
            value=f"Menampilkan: **{title}**",
            inline=False
        )
        
        return embed

class LeaderboardView(View):
    def __init__(self, ctx, user_stats):
        super().__init__(timeout=120)
        self.ctx = ctx
        self.user_stats = user_stats
        self.add_item(LeaderboardSelect(ctx, user_stats))
    
    async def on_timeout(self):
        for child in self.children:
            child.disabled = True
        try:
            await self.message.edit(view=self)
        except:
            pass

class Leaderboard(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["lb"])
    async def leaderboard(self, ctx, kategori: str = None):
        """Menampilkan papan peringkat dengan dropdown interaktif"""
        user_stats = load_data()
        
        if not user_stats:
            return await ctx.send("Belum ada data pemain di database! 😅")
        
        view = LeaderboardView(ctx, user_stats)
        
        # Buat embed default
        kategori_awal = (kategori or "gold").lower()
        if kategori_awal not in ("gold", "level", "token", "streak"):
            kategori_awal = "gold"
        default_embed = await view.children[0].buat_leaderboard(kategori_awal)
        
        message = await ctx.send(embed=default_embed, view=view)
        view.message = message

    @commands.command(aliases=["tg"])
    async def topgold(self, ctx):
        await self.leaderboard(ctx, "gold")

    @commands.command(aliases=["tlv"])
    async def toplevel(self, ctx):
        await self.leaderboard(ctx, "level")

    @commands.command(aliases=["tt"])
    async def toptoken(self, ctx):
        await self.leaderboard(ctx, "token")

    @commands.command(aliases= ["ts"])
    async def topstreak(self, ctx):
        await self.leaderboard(ctx, "streak")

async def setup(bot):
    await bot.add_cog(Leaderboard(bot))