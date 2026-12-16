import discord
from discord.ext import commands
from db import load_data, save_data
from utils.items import POOL_HADIAH, HARGA_ITEM, ID_ITEM, ITEM_RARITY, get_item_id

class Tas(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["inv", "inventory"])
    async def tas(self, ctx):
        user_stats = load_data()
        user_id = str(ctx.author.id)
        
        if user_id not in user_stats:
            await ctx.send("🎒 **Tas:**\nKosong melompong, gacha makanya!")
            return

        inventory_sekarang = user_stats[user_id].get("inventory", [])

        item_spesial = ["⭐", "🌟", "✨", "⚡", "🚀", "🔥", "🎁"]
        if "history_tas" in user_stats[user_id]:
            user_stats[user_id]["history_tas"] = [
                item for item in user_stats[user_id]["history_tas"]
                if item in inventory_sekarang or item not in item_spesial
            ]
        save_data(user_stats) # Simpan pembersihan ke database
        
        # 1. BIKIN/UPDATE HISTORY ITEM (SISTEM KOLEKSI)
        if "history_tas" not in user_stats[user_id]:
            user_stats[user_id]["history_tas"] = []
            
        ada_item_baru = False
        for item in inventory_sekarang:
            if item not in user_stats[user_id]["history_tas"]:
                user_stats[user_id]["history_tas"].append(item)
                ada_item_baru = True
                
        if ada_item_baru:
            save_data(user_stats)

        if not user_stats[user_id]["history_tas"]:
            await ctx.send("🎒 **Tas:**\nKosong melompong, gacha makanya!")
            return

        # 2. HITUNG JUMLAH (MULAI DARI 0 UNTUK SEMUA ITEM DI HISTORY)
        rekap_tas = {item: 0 for item in user_stats[user_id]["history_tas"]}
        for item in inventory_sekarang:
            rekap_tas[item] += 1

        # 3. KELOMPOKKAN BERDASARKAN RARITY
        rarity_emoji = {"Secret": "⚫", "Transcendent": "🔶", "Cosmic": "🔷", "Celestial": "🟤", "Divine": "🟠", "Mythic": "🔴", "Legendary": "🟡", "Epic": "🟣", "Rare": "🔵", "Uncommon": "🟢", "Common": "⚪", "Spesial": "✨"}
        nama_rarity = {"Spesial": "Buff & Peti", "Common": "Common", "Uncommon": "Uncommon", "Rare": "Rare", "Epic": "Epic", "Legendary": "Legendary", "Mythic": "Mythic", "Divine": "Divine", "Celestial": "Celestial", "Cosmic": "Cosmic", "Transcendent": "Transcendent", "Secret": "Secret"}
        warna_rarity = {"Spesial": 0xFEE75C, "Common": 0x95A5A6, "Uncommon": 0x2ECC71, "Rare": 0x3498DB, "Epic": 0x9B59B6, "Legendary": 0xF1C40F, "Mythic": 0xE74C3C, "Divine": 0xE67E22, "Celestial": 0x8B5A2B, "Cosmic": 0x1F6FEB, "Transcendent": 0xFF9F1C, "Secret": 0x4B0082}
        urutan_rarity = ["Spesial", "Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Divine", "Celestial", "Cosmic", "Transcendent", "Secret"]
        grup_tas = {r: [] for r in urutan_rarity}

        for item_name, jumlah in rekap_tas.items():
            r = ITEM_RARITY.get(item_name, "Common")
            if r in grup_tas:
                item_id = get_item_id(item_name) or 999
                grup_tas[r].append((int(item_id) if item_id else 999, item_name, jumlah))

        # 4. STATISTIK TAS (koleksi, total item, nilai jual)
        total_item = len(inventory_sekarang)
        nilai_tas = sum(HARGA_ITEM.get(i, 0) for i in inventory_sekarang)
        semua_item_gacha = {item[1] for item in POOL_HADIAH}
        punya_koleksi = len(semua_item_gacha & set(user_stats[user_id]["history_tas"]))
        total_koleksi = len(semua_item_gacha)
        isi_bar = round(10 * punya_koleksi / total_koleksi) if total_koleksi else 0
        bar_koleksi = "▰" * isi_bar + "▱" * (10 - isi_bar)
        nilai_teks = f"{nilai_tas:,}".replace(",", ".")

        # Warna embed mengikuti rarity tertinggi yang sedang kamu pegang
        warna_embed = 0x95A5A6
        for r in urutan_rarity:
            if r != "Spesial" and any(jml > 0 for _, _, jml in grup_tas[r]):
                warna_embed = warna_rarity[r]

        # 5. TAMPILAN EMBED
        embed = discord.Embed(
            title="🎒 TAS PENYIMPANAN",
            description=(
                f"📖 **Koleksi**  {bar_koleksi}  **{punya_koleksi}/{total_koleksi}**\n"
                f"📦 **{total_item}** item  •  💰 Nilai jual **{nilai_teks}** G"
            ),
            color=warna_embed
        )
        embed.set_author(name=ctx.author.name, icon_url=ctx.author.display_avatar.url)
        embed.set_thumbnail(url=ctx.author.display_avatar.url)

        ITEM_PER_BARIS = 5  # tiap 5 item pindah ke baris berikutnya
        for r in urutan_rarity:
            if not grup_tas[r]:
                continue
            grup_tas[r].sort(key=lambda x: x[0])
            total_r = sum(jml for _, _, jml in grup_tas[r])
            item_berjejer = [f"`{item_id}` {item_name}×{jml}" for item_id, item_name, jml in grup_tas[r]]
            baris = ["   ".join(item_berjejer[i:i + ITEM_PER_BARIS]) for i in range(0, len(item_berjejer), ITEM_PER_BARIS)]
            nilai_field = "\n".join(baris)
            if len(nilai_field) > 1024:
                nilai_field = nilai_field[:1020] + "…"
            embed.add_field(
                name=f"{rarity_emoji.get(r, '•')} {nama_rarity[r]}  ·  {total_r} item",
                value=nilai_field,
                inline=False
            )

        embed.set_footer(text="Miu jual <id> • Miu tukar <id> • Miu pakai <id>")

        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Tas(bot))
