import discord
from discord.ext import commands
from db import load_data
from utils.items import HARGA_ITEM, ID_ITEM, ITEM_RARITY, get_item_id
from utils.buffs import EFEK_BUFF

WARNA_RARITY = {
    "Spesial": 0xFEE75C, "Common": 0x95A5A6, "Uncommon": 0x2ECC71, "Rare": 0x3498DB,
    "Epic": 0x9B59B6, "Legendary": 0xF1C40F, "Mythic": 0xE74C3C, "Divine": 0xE67E22,
    "Celestial": 0x8B5A2B, "Cosmic": 0x1F6FEB, "Transcendent": 0xFF9F1C, "Secret": 0x4B0082,
}


def format_angka(n):
    return f"{n:,}".replace(",", ".")


class Cek(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="cek", aliases=["check"])
    async def cek(self, ctx, *, arg: str = None):
        """Cek detail item di tasmu. Contoh: Miu cek 1"""
        if not arg:
            return await ctx.send("Mau cek item apa? Sebutin ID atau emojinya! Contoh: `Miu cek 1` 🔎")

        user_stats = load_data()
        user_id = str(ctx.author.id)
        data_user = user_stats.get(user_id, {})
        inventory = data_user.get("inventory", [])

        target = arg.strip()
        target = ID_ITEM.get(target, target)  # boleh pakai ID atau emoji langsung

        jumlah_di_tas = inventory.count(target)
        catatan_dapat = data_user.get("total_didapat", {})

        # Item yang PERNAH didapat bisa dicek terus (walau sudah habis dijual/ditukar/dipakai)
        pernah_dapat = (
            jumlah_di_tas > 0
            or target in catatan_dapat
            or target in data_user.get("history_tas", [])
        )
        if not pernah_dapat:
            return await ctx.send("Kamu belum pernah dapat item itu, jadi belum bisa dicek. 🔒 (Item yang pernah kamu dapat bisa dicek terus)")

        rarity = ITEM_RARITY.get(target, "Common")
        item_id = get_item_id(target)
        harga_gold = HARGA_ITEM.get(target, 0)

        embed = discord.Embed(
            title=f"🔎 {target}  ·  {rarity}",
            color=WARNA_RARITY.get(rarity, 0x95A5A6)
        )
        embed.set_author(name=ctx.author.name, icon_url=ctx.author.display_avatar.url)

        if item_id:
            embed.add_field(name="🆔 ID", value=f"`{item_id}`", inline=True)
        embed.add_field(name="📦 Di tas", value=f"**{jumlah_di_tas}x**", inline=True)

        if harga_gold > 0:
            harga_token = max(1, harga_gold // 2)
            total_tercatat = max(catatan_dapat.get(target, 0), jumlah_di_tas)
            embed.add_field(name="💰 Jual", value=f"**{format_angka(harga_gold)}** Gold", inline=True)
            embed.add_field(name="🎫 Tukar", value=f"**{format_angka(harga_token)}** Token", inline=True)
            if total_tercatat > 0:
                teks_total = f"**{total_tercatat}x**"
            else:
                teks_total = "Pernah didapat ✅ (jumlahnya tidak tercatat)"
            embed.add_field(name="📈 Total didapat", value=teks_total, inline=True)
            if jumlah_di_tas > 0:
                embed.add_field(
                    name="🧮 Nilai semua milikmu",
                    value=f"{format_angka(harga_gold * jumlah_di_tas)} Gold  /  {format_angka(harga_token * jumlah_di_tas)} Token",
                    inline=False
                )
            embed.set_footer(text="Jumlah didapat dihitung sejak fitur ini aktif • Miu jual / Miu tukar")
        else:
            efek = EFEK_BUFF.get(target)
            if efek and efek["tipe"] == "multiplier":
                keterangan = f"**{efek['nama']}**: hasil gacha x{efek['multiplier']} selama {efek['durasi_pakai']} tarikan."
            elif efek:
                keterangan = f"**{efek['nama']}**: peluang item langka naik sedikit selama {efek['durasi_pakai']} tarikan."
            elif target == "🎁":
                keterangan = "Peti berisi buff acak. Buka lewat `Miu pakai 20` atau `Miu pakai 20 all`."
            else:
                keterangan = "Item khusus."
            total_buff = catatan_dapat.get(target, 0)
            if total_buff > 0:
                embed.add_field(name="📈 Total didapat", value=f"**{total_buff}x**", inline=True)
            embed.add_field(name="✨ Efek", value=keterangan, inline=False)
            embed.add_field(name="🚫 Harga", value="Tidak bisa dijual atau ditukar", inline=False)
            embed.set_footer(text="Pakai lewat Miu pakai <id>")

        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Cek(bot))
