import discord
from discord.ext import commands

from db import load_data, save_data
from utils import prajurit as P

# Catatan: antara load_data() dan save_data() sengaja TIDAK ada `await`,
# supaya data tidak tertimpa command lain.


class Shop(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def embed_shop(self, ctx, user, shop):
        e = discord.Embed(title=f"🏪 Shop Prajurit {ctx.author.display_name}", color=discord.Color.gold())
        for i, kode in enumerate(shop["isi"], 1):
            if kode is None:
                e.add_field(name=f"Slot {i}", value="❌ Terjual", inline=False)
            else:
                harga = P.RARITY[P.POOL[kode]["rarity"]]["harga"]
                e.add_field(name=f"Slot {i} — {harga:,} Gold", value=P.teks(kode), inline=False)
        e.set_footer(text=f"Gold: {user['gold']:,} · Reset 00:00 WIB · "
                          f"{ctx.clean_prefix}buy <slot>")
        return e

    @commands.command()
    async def shop(self, ctx):
        data = load_data()
        user, pr = P.profil(data, ctx.author.id)
        shop = P.shop_pemain(pr)
        save_data(data)
        await ctx.send(embed=self.embed_shop(ctx, user, shop))

    @commands.command()
    async def buy(self, ctx, slot: int = 0):
        if not 1 <= slot <= P.SLOT_SHOP:
            return await ctx.send(f"Pakai: `{ctx.clean_prefix}buy <1-{P.SLOT_SHOP}>`")
        data = load_data()
        user, pr = P.profil(data, ctx.author.id)
        lama = pr.get("shop")
        if lama and lama["tanggal"] != P.hari_ini():
            return await ctx.send(f"Shop sudah reset, cek dulu `{ctx.clean_prefix}shop`.")
        shop = P.shop_pemain(pr)
        kode = shop["isi"][slot - 1]
        if kode is None:
            return await ctx.send("Slot itu sudah terjual.")
        harga = P.RARITY[P.POOL[kode]["rarity"]]["harga"]
        if user["gold"] < harga:
            save_data(data)
            return await ctx.send(f"Gold kurang. Harga {harga:,}G, kamu punya {user['gold']:,}G.")
        user["gold"] -= harga
        pr["nomor"] += 1
        uid = str(pr["nomor"])
        pr["koleksi"][uid] = kode
        shop["isi"][slot - 1] = None
        save_data(data)
        await ctx.send(f"✅ Dapat **{P.POOL[kode]['nama']}** (ID `{uid}`). "
                       f"Pasang: `{ctx.clean_prefix}equip {uid}`")


async def setup(bot):
    await bot.add_cog(Shop(bot))
