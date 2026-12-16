import discord
import re
from discord.ext import commands
from db import load_data, save_data
from utils.items import POOL_HADIAH, HARGA_ITEM, ID_ITEM

class Jual(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def jual(self, ctx, *, arg: str = None):
        user_stats = load_data()
        user_id = str(ctx.author.id)
        
        if user_id not in user_stats or not user_stats[user_id].get("inventory"):
            await ctx.send("Tas kamu aja kosong melompong. Ngobrol dulu sana atau gacha! 😝")
            return

        if not arg:
            await ctx.send("Eh, sebutin dong ID item/jumlahnya, atau warna rarity-nya! Contoh: `Miu jual 1 10`, `Miu jual 1 all` (semua item 1), `Miu jual ungu`, atau `Miu jual all` (semua isi tas) 🧐")
            return
            
        arg_lower = arg.strip().lower()
        map_rarity_input = {
            "putih": "Common", "common": "Common", 
            "hijau": "Uncommon", "uncommon": "Uncommon", 
            "biru": "Rare", "rare": "Rare", 
            "ungu": "Epic", "epic": "Epic", 
            "kuning": "Legendary", "emas": "Legendary", "legendary": "Legendary", 
            "merah": "Mythic", "mythic": "Mythic",
            "oranye": "Divine", "divine": "Divine",
            "coklat": "Celestial", "celestial": "Celestial",
            "cosmic": "Cosmic", "transcendent": "Transcendent",
            "hitam": "Secret", "secret": "Secret",
        }
        
        # "Miu jual all" = jual SEMUA item yang bisa dijual (buff & peti 🎁 tidak ikut)
        if arg_lower in ("all", "semua"):
            await self.jual_semua(ctx, user_stats, user_id)
            return

        if arg_lower in map_rarity_input:
            await self.jual_per_rarity(ctx, user_stats, user_id, map_rarity_input[arg_lower])
            return

        await self.jual_satuan(ctx, user_stats, user_id, arg.strip())

    async def jual_semua(self, ctx, user_stats, user_id):
        inventory_baru, total_dapat, barang_terjual = [], 0, {}

        if "history_tas" not in user_stats[user_id]:
            user_stats[user_id]["history_tas"] = []

        for item in user_stats[user_id]["inventory"]:
            harga_satuan = HARGA_ITEM.get(item, 0)
            if harga_satuan > 0:
                total_dapat += harga_satuan
                barang_terjual[item] = barang_terjual.get(item, 0) + 1
                if item not in user_stats[user_id]["history_tas"]:
                    user_stats[user_id]["history_tas"].append(item)
            else:
                inventory_baru.append(item)  # buff, peti, dll tetap disimpan

        if not barang_terjual:
            await ctx.send("Nggak ada item yang bisa dijual di tasmu. (Buff & peti 🎁 nggak ikut dijual) 🙄")
            return

        user_stats[user_id]["inventory"] = inventory_baru
        user_stats[user_id]["gold"] += total_dapat
        save_data(user_stats)

        total_item = sum(barang_terjual.values())
        urut = sorted(barang_terjual.items(), key=lambda x: HARGA_ITEM.get(x[0], 0) * x[1], reverse=True)
        rekap_teks = ", ".join([f"{jml}x {emoji}" for emoji, jml in urut])
        if len(rekap_teks) > 1200:
            rekap_teks = ", ".join([f"{jml}x {emoji}" for emoji, jml in urut[:15]]) + f", dan {len(urut) - 15} jenis lainnya"

        sisa_spesial = len(inventory_baru)
        catatan = f"\n(Buff/peti yang tidak ikut dijual: {sisa_spesial})" if sisa_spesial else ""
        await ctx.send(
            f"🛍️ **BORONG!** {ctx.author.mention} menjual semua isi tas!\n"
            f"Terjual **{total_item} item**: {rekap_teks}\n"
            f"Total dapet: **{total_dapat} Gold**. (Sisa Gold: {user_stats[user_id]['gold']}G) 💰{catatan}"
        )

    async def jual_per_rarity(self, ctx, user_stats, user_id, target_rarity):
        item_di_rarity_ini = [item[1] for item in POOL_HADIAH if item[0] == target_rarity]
        inventory_baru, total_dapat, barang_terjual = [], 0, {}

        if "history_tas" not in user_stats[user_id]:
            user_stats[user_id]["history_tas"] = []

        for item in user_stats[user_id]["inventory"]:
            if item in item_di_rarity_ini:
                harga_satuan = HARGA_ITEM.get(item, 0)
                if harga_satuan > 0:
                    total_dapat += harga_satuan
                    barang_terjual[item] = barang_terjual.get(item, 0) + 1
                    if item not in user_stats[user_id]["history_tas"]:
                        user_stats[user_id]["history_tas"].append(item)
                else:
                    inventory_baru.append(item)
            else:
                inventory_baru.append(item)

        if not barang_terjual:
            await ctx.send(f"Hadeh, kamu nggak punya item dengan rarity **{target_rarity}** di dalam tas buat dijual. 🙄")
            return

        user_stats[user_id]["inventory"] = inventory_baru
        user_stats[user_id]["gold"] += total_dapat
        save_data(user_stats)
        
        rekap_teks = ", ".join([f"{jml}x {emoji}" for emoji, jml in barang_terjual.items()])
        await ctx.send(f"🛍️ Laku Keras! {ctx.author.mention} memborong jual semua item **{target_rarity}**!\nTerjual: {rekap_teks}\nTotal dapet: **{total_dapat} Gold**. (Sisa Gold: {user_stats[user_id]['gold']}G) 💰")

    async def jual_satuan(self, ctx, user_stats, user_id, arg):
        jumlah_jual, item_yang_dicari = 1, arg.strip()
        jual_semua = False

        # Format yang didukung: "1 10", "1 all", "🗿 5", "10 🗿", "all 1"
        # (jumlah boleh angka atau "all" = jual semua item itu)
        token = item_yang_dicari.split()
        def adalah_jumlah(t):
            return t.isdigit() or t.lower() == "all"

        if len(token) == 1 and token[0].lower() == "all":
            return await ctx.send("Sebutin item yang mau dijual semuanya! Contoh: `Miu jual 1 all` atau `Miu jual 🗿 all` 🧐")

        jumlah_teks = None
        if len(token) >= 2 and token[0].lower() == "all":
            # "all 1" -> jual semua item 1
            jumlah_teks, item_yang_dicari = "all", " ".join(token[1:])
        elif len(token) >= 2 and adalah_jumlah(token[-1]):
            item_yang_dicari, jumlah_teks = " ".join(token[:-1]), token[-1]
        elif len(token) >= 2 and adalah_jumlah(token[0]):
            jumlah_teks, item_yang_dicari = token[0], " ".join(token[1:])

        if jumlah_teks is not None:
            if jumlah_teks.lower() == "all":
                jual_semua = True
            else:
                jumlah_jual = int(jumlah_teks)

        if not jual_semua and jumlah_jual <= 0:
            return await ctx.send("Yee, mana bisa jual barang jumlahnya nol atau minus! 🙄")

        if item_yang_dicari in ID_ITEM:
            item_yang_dicari = ID_ITEM[item_yang_dicari]

        nama_asli_item, jumlah_dimiliki = None, 0
        for item in user_stats[user_id]["inventory"]:
            if item == item_yang_dicari:
                if not nama_asli_item:
                    nama_asli_item = item
                jumlah_dimiliki += 1

        if not nama_asli_item:
            return await ctx.send(f"Hadeh, halu ya? Kamu nggak punya item **{item_yang_dicari}** di dalam tas. 🙄")
            
        if jual_semua:
            jumlah_jual = jumlah_dimiliki

        if jumlah_dimiliki < jumlah_jual:
            return await ctx.send(f"Mau nipu bandar ya? 🤨 Kamu cuma punya **{jumlah_dimiliki}x {nama_asli_item}**, tapi mau jual {jumlah_jual}!")

        # SIMPAN KE HISTORY TAS DULU SEBELUM ITEM HAPUS DARI INVENTORY
        if "history_tas" not in user_stats[user_id]:
            user_stats[user_id]["history_tas"] = []
        if nama_asli_item not in user_stats[user_id]["history_tas"]:
            user_stats[user_id]["history_tas"].append(nama_asli_item)

        # PROSES HAPUS ITEM DARI INVENTORY
        sisa_hapus = jumlah_jual
        inventory_baru = []
        for item in user_stats[user_id]["inventory"]:
            if item == nama_asli_item and sisa_hapus > 0:
                sisa_hapus -= 1
            else:
                inventory_baru.append(item)

        user_stats[user_id]["inventory"] = inventory_baru
        
        total_dapat = HARGA_ITEM.get(nama_asli_item, 5) * jumlah_jual
        user_stats[user_id]["gold"] += total_dapat
        save_data(user_stats)
        
        kata_jual = "menjual SEMUA" if jual_semua else "menjual"
        await ctx.send(f"🛍️ Laku! {ctx.author.mention} {kata_jual} **{jumlah_jual}x {nama_asli_item}** dan dapet **{total_dapat} Gold**. (Sisa Gold: {user_stats[user_id]['gold']}G) 💰")

    @commands.command(aliases=["harga"])
    async def price(self, ctx, *, item: str = None):
        if not item:
            await ctx.send("Eh, mau cek harga item apa? Contoh: `Miu harga 🗿` atau `Miu harga 1` 🧐")
            return
            
        item_key = item.strip()
        if item_key in ID_ITEM:
            item_key = ID_ITEM[item_key]
            
        harga = HARGA_ITEM.get(item_key, 0)
        
        if harga > 0:
            await ctx.send(f"💰 Harga jual **{item_key}** adalah **{harga} Gold** per item.")
        else:
            await ctx.send(f"❓ Item **{item_key}** tidak ditemukan atau tidak bisa dijual. Coba cek `Miu tas` dulu! 😝")

async def setup(bot):
    await bot.add_cog(Jual(bot))
