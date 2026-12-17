import discord
import re
from discord.ext import commands
from db import load_data, save_data
from utils.items import POOL_HADIAH, HARGA_ITEM, ID_ITEM

class Tukar(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["convert", "cv"])
    async def tukar(self, ctx, *, arg: str = None):
        user_stats = load_data()
        user_id = str(ctx.author.id)

        if user_id not in user_stats or not user_stats[user_id].get("inventory"):
            return await ctx.send("Tas kamu kosong melompong! Cari item dulu lewat gacha atau looting. 😝")

        if not arg:
            return await ctx.send("Eh, sebutin dong item dan jumlah yang mau ditukar jadi Token! Contoh: `Miu tukar 1 10`, `Miu tukar 1 all` (semua item 1), atau `Miu tukar all` (semua isi tas) 🧐")
            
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

        # "Miu tukar all" = tukar SEMUA item yang bisa ditukar jadi Token (buff & peti tidak ikut)
        if arg_lower in ("all", "semua"):
            inventory_baru, total_token_dapat, barang_ditukar = [], 0, {}
            if "history_tas" not in user_stats[user_id]:
                user_stats[user_id]["history_tas"] = []

            for item in user_stats[user_id].get("inventory", []):
                harga_gold = HARGA_ITEM.get(item, 0)
                if harga_gold > 0:
                    total_token_dapat += max(1, harga_gold // 2)
                    barang_ditukar[item] = barang_ditukar.get(item, 0) + 1
                    if item not in user_stats[user_id]["history_tas"]:
                        user_stats[user_id]["history_tas"].append(item)
                else:
                    inventory_baru.append(item)

            if not barang_ditukar:
                return await ctx.send("Nggak ada item yang bisa ditukar di tasmu. (Buff & peti 🎁 nggak ikut ditukar) 🙄")

            user_stats[user_id]["inventory"] = inventory_baru
            user_stats[user_id]["worker_token"] = user_stats[user_id].get("worker_token", 0) + total_token_dapat
            save_data(user_stats)

            total_item = sum(barang_ditukar.values())
            urut = sorted(barang_ditukar.items(), key=lambda x: HARGA_ITEM.get(x[0], 0) * x[1], reverse=True)
            rekap_teks = ", ".join([f"{emoji}x{jml}" for emoji, jml in urut])
            if len(rekap_teks) > 1200:
                rekap_teks = ", ".join([f"{emoji}x{jml}" for emoji, jml in urut[:15]]) + f", dan {len(urut) - 15} jenis lainnya"
            catatan = f"\n(Buff/peti yang tidak ikut ditukar: {len(inventory_baru)})" if inventory_baru else ""
            return await ctx.send(
                f"🎟️ **TUKAR SEMUA!** {ctx.author.mention} menukar semua isi tas!\n"
                f"Tertukar **{total_item} item**: {rekap_teks}\n"
                f"Total dapet: **{total_token_dapat} Token (🎫)**. Total Token kamu: **{user_stats[user_id]['worker_token']}** ✨{catatan}"
            )

        if arg_lower in map_rarity_input:
            target_rarity = map_rarity_input[arg_lower]
            item_di_rarity_ini = [item[1] for item in POOL_HADIAH if item[0] == target_rarity]
            
            inventory_baru, total_token_dapat, barang_ditukar = [], 0, {}

            for item in user_stats[user_id].get("inventory", []):
                if item in item_di_rarity_ini:
                    harga_gold = HARGA_ITEM.get(item, 0)
                    if harga_gold > 0:
                        harga_token = max(1, harga_gold // 2)
                        total_token_dapat += harga_token
                        barang_ditukar[item] = barang_ditukar.get(item, 0) + 1
                        if "history_tas" not in user_stats[user_id]:
                            user_stats[user_id]["history_tas"] = []
                        if item not in user_stats[user_id]["history_tas"]:
                            user_stats[user_id]["history_tas"].append(item)
                    else:
                        inventory_baru.append(item)
                else:
                    inventory_baru.append(item)

            if not barang_ditukar:
                return await ctx.send(f"Hadeh, kamu nggak punya item rarity **{target_rarity}** buat ditukar. 🙄")

            user_stats[user_id]["inventory"] = inventory_baru
            user_stats[user_id]["worker_token"] = user_stats[user_id].get("worker_token", 0) + total_token_dapat
            save_data(user_stats)

            rekap_teks = ", ".join([f"{emoji}x{jml}" for emoji, jml in barang_ditukar.items()])
            return await ctx.send(f"🎟️ **SUKSES TUKAR BORONGAN!**\nMenukar item **{target_rarity}**: {rekap_teks}\nTotal dapet: **{total_token_dapat} Token (🎫)**. ✨")

        if "worker_token" not in user_stats[user_id]: 
            user_stats[user_id]["worker_token"] = 0

        jumlah_tukar, item_yang_dicari = 1, arg.strip()
        tukar_semua = False

        # Format: "1 10", "1 all", "🗿 5", "10 🗿", "all 1" (jumlah boleh angka atau "all")
        token = item_yang_dicari.split()
        def adalah_jumlah(t):
            return t.isdigit() or t.lower() == "all"

        jumlah_teks = None
        if len(token) >= 2 and token[0].lower() == "all":
            jumlah_teks, item_yang_dicari = "all", " ".join(token[1:])
        elif len(token) >= 2 and adalah_jumlah(token[-1]):
            item_yang_dicari, jumlah_teks = " ".join(token[:-1]), token[-1]
        elif len(token) >= 2 and adalah_jumlah(token[0]):
            jumlah_teks, item_yang_dicari = token[0], " ".join(token[1:])

        if jumlah_teks is not None:
            if jumlah_teks.lower() == "all":
                tukar_semua = True
            else:
                jumlah_tukar = int(jumlah_teks)

        if not tukar_semua and jumlah_tukar <= 0:
            return await ctx.send("Yee, mana bisa nukar barang jumlahnya nol atau minus! 🙄")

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
        if tukar_semua:
            jumlah_tukar = jumlah_dimiliki
        if jumlah_dimiliki < jumlah_tukar: 
            return await ctx.send(f"Item di tas kurang! Kamu cuma punya **{jumlah_dimiliki}x {nama_asli_item}**, tapi mau tukar {jumlah_tukar}!")

        harga_satuan_gold = HARGA_ITEM.get(nama_asli_item, 0)
        if harga_satuan_gold <= 0: 
            return await ctx.send(f"Item **{nama_asli_item}** adalah item khusus/quest dan tidak bisa ditukar jadi Token! 🛑")

        harga_satuan_token = max(1, harga_satuan_gold // 2)
        total_token_dapat = harga_satuan_token * jumlah_tukar

        if "history_tas" not in user_stats[user_id]:
            user_stats[user_id]["history_tas"] = []
        if nama_asli_item not in user_stats[user_id]["history_tas"]:
            user_stats[user_id]["history_tas"].append(nama_asli_item)

        for _ in range(jumlah_tukar): 
            user_stats[user_id]["inventory"].remove(nama_asli_item)
        user_stats[user_id]["worker_token"] += total_token_dapat
        save_data(user_stats)

        kata_tukar = " SEMUA" if tukar_semua else ""
        await ctx.send(f"🎟️ **SUKSES MENUKAR!** {ctx.author.mention} menukarkan{kata_tukar} **{jumlah_tukar}x {nama_asli_item}** menjadi **{total_token_dapat} Token Pekerja** (🎫).\nTotal Token kamu sekarang: **{user_stats[user_id]['worker_token']} Token** ✨")

    @commands.command(aliases=["p"])
    async def ping(self, ctx):
        latency = round(self.bot.latency * 1000)
        await ctx.send(f"🏓 Pong! Latency: **{latency}ms**")

async def setup(bot):
    await bot.add_cog(Tukar(bot))
