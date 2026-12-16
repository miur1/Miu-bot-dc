import discord
from discord.ext import commands

from db import load_data, save_data
from utils import prajurit as P


class Tim(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def prajurit(self, ctx, halaman: int = 1):
        _, pr = P.profil(load_data(), ctx.author.id)
        semua = list(pr["koleksi"].items())
        if not semua:
            return await ctx.send(f"Belum punya prajurit. Cek `{ctx.clean_prefix}shop`.")
        total = (len(semua) + 7) // 8
        halaman = max(1, min(halaman, total))
        e = discord.Embed(title=f"🎖️ Prajurit {ctx.author.display_name}", color=discord.Color.blurple())
        for uid, kode in semua[(halaman - 1) * 8:halaman * 8]:
            tanda = " ✅ di tim" if uid in pr["tim"] else ""
            e.add_field(name=f"ID {uid}{tanda}", value=P.teks(kode, *P.level_exp(pr, uid)), inline=False)
        e.set_footer(text=f"Halaman {halaman}/{total} · {ctx.clean_prefix}prajurit <halaman>")
        await ctx.send(embed=e)

    @commands.command()
    async def team(self, ctx):
        _, pr = P.profil(load_data(), ctx.author.id)
        isi = [f"`{uid}` {P.teks(pr['koleksi'][uid], *P.level_exp(pr, uid))}" for uid in pr["tim"]]
        await ctx.send(embed=discord.Embed(
            title=f"⚔️ Tim {ctx.author.display_name} ({len(isi)}/{P.MAKS_TIM})",
            description=f"🔥 Win streak NPC: **{pr.get('streak', 0)}**\n\n" + ("\n\n".join(isi) or f"Kosong. Pakai `{ctx.clean_prefix}equip <id>`.")))

    @commands.command()
    async def equip(self, ctx, uid: str = ""):
        data = load_data()
        _, pr = P.profil(data, ctx.author.id)
        if uid not in pr["koleksi"]:
            return await ctx.send(f"ID tidak ada. Cek `{ctx.clean_prefix}prajurit`.")
        if uid in pr["tim"]:
            return await ctx.send("Prajurit itu sudah di tim.")
        if len(pr["tim"]) >= P.MAKS_TIM:
            return await ctx.send(f"Tim penuh. Lepas dulu: `{ctx.clean_prefix}unequip <id>`.")
        pr["tim"].append(uid)
        save_data(data)
        await ctx.send(f"✅ {P.POOL[pr['koleksi'][uid]]['nama']} masuk tim ({len(pr['tim'])}/{P.MAKS_TIM}).")

    @commands.command()
    async def unequip(self, ctx, uid: str = ""):
        data = load_data()
        _, pr = P.profil(data, ctx.author.id)
        if uid not in pr["tim"]:
            return await ctx.send("ID itu tidak ada di tim.")
        pr["tim"].remove(uid)
        save_data(data)
        await ctx.send("✅ Dikeluarkan dari tim.")


async def setup(bot):
    await bot.add_cog(Tim(bot))
