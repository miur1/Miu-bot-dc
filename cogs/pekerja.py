import discord
import time
import math
from utils.catat import catat_dapat
import random
from discord.ext import commands
from db import load_data, save_data
from utils.items import POOL_HADIAH

MAX_LEVEL = 100
EXP_PER_LEVEL = 200  # butuh (lvl * 200) token untuk naik dari lvl ke lvl+1

BATAS_MAKS_DURASI_MENIT = 24 * 60  # sewa maksimal 24 jam sekali jalan


def format_durasi(detik):
    detik = int(detik)
    jam, sisa = divmod(detik, 3600)
    menit, dtk = divmod(sisa, 60)
    bagian = []
    if jam: bagian.append(f"{jam} Jam")
    if menit: bagian.append(f"{menit} Menit")
    if dtk and not jam: bagian.append(f"{dtk} Detik")
    return " ".join(bagian) if bagian else "0 Detik"



def buat_progress_bar(persen):
    persen = max(0, min(100, persen))
    kotak_terisi = round(persen / 10)  # Total 10 kotak
    kotak_kosong = 10 - kotak_terisi
    return f"[{'█' * kotak_terisi}{'░' * kotak_kosong}] {persen}%"


def hitung_persen(exp, lvl):
    if lvl >= MAX_LEVEL:
        return 100
    return int((exp / (lvl * EXP_PER_LEVEL)) * 100)


class Pekerja(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="sewa")
    async def sewa_cepat(self, ctx, *, nominal: str = None):
        """Jalan pintas: Miu sewa 100 = Miu pekerja sewa 100"""
        await self.pekerja.callback(self, ctx, "sewa", argumen=nominal)

    @commands.command(aliases=["worker", "wr"])
    async def pekerja(self, ctx, aksi: str = None, *, argumen: str = None):
        user_stats = load_data()
        user_id = str(ctx.author.id)

        # ----------------------------------------------------
        # INISIALISASI DATA
        # ----------------------------------------------------
        if user_id not in user_stats:
            user_stats[user_id] = {"xp": 0, "level": 1, "gold": 0, "inventory": []}
        if "pekerja" not in user_stats[user_id]:
            user_stats[user_id]["pekerja"] = {
                "mula_kerja": 0, "durasi_detik": 0, "status": "idle",
                "lvl_keberuntungan": 1, "exp_keberuntungan": 0,
                "lvl_jumlah": 1, "exp_jumlah": 0,
                "lvl_durasi": 1, "exp_durasi": 0,
                "lvl_gain": 1, "exp_gain": 0,
            }
        if "worker_token" not in user_stats[user_id]:
            user_stats[user_id]["worker_token"] = 0

        data_p = user_stats[user_id]["pekerja"]

        # Pemain lama belum punya key gain, jadi diisi default
        data_p.setdefault("lvl_gain", 1)
        data_p.setdefault("exp_gain", 0)
        data_p.setdefault("lvl_durasi", 1)
        data_p.setdefault("exp_durasi", 0)

        gold_user = user_stats[user_id].get("gold", 0)
        token_user = user_stats[user_id].get("worker_token", 0)
        sekarang = time.time()

        # ----------------------------------------------------
        # RUMUS STAT
        # ----------------------------------------------------
        lvl_luck = data_p["lvl_keberuntungan"]
        lvl_jumlah = data_p["lvl_jumlah"]
        lvl_durasi = data_p["lvl_durasi"]
        lvl_gain = data_p["lvl_gain"]

        luck_pct = int(10 + (lvl_luck - 1) * (40 / 99))                      # 10% -> 50%
        durasi_menit = int(15 + (lvl_durasi - 1) * (705 / 99))               # 15 menit -> 12 jam
        kapasitas_item = int(5 + (lvl_jumlah - 1) * 1) + int((lvl_durasi - 1) * 0.5)
        token_per_klaim = int(20 + (lvl_gain - 1) * (480 / 99))              # 20 -> 500 token

        biaya_standar = int(200 + (durasi_menit * 10) + (kapasitas_item * 30) + (luck_pct * 30))

        jam_d = durasi_menit // 60
        menit_d = durasi_menit % 60
        teks_durasi = f"{jam_d:02d}.{menit_d:02d} jam"

        # ----------------------------------------------------
        # MENU TAMPILAN UTAMA
        # ----------------------------------------------------
        if not aksi:
            bar_l = buat_progress_bar(hitung_persen(data_p.get("exp_keberuntungan", 0), lvl_luck))
            bar_j = buat_progress_bar(hitung_persen(data_p.get("exp_jumlah", 0), lvl_jumlah))
            bar_d = buat_progress_bar(hitung_persen(data_p.get("exp_durasi", 0), lvl_durasi))
            bar_g = buat_progress_bar(hitung_persen(data_p.get("exp_gain", 0), lvl_gain))

            teks = "```yaml\n"
            teks += f"👷 PEKERJA PRIBADI: {ctx.author.name}\n"
            teks += f"💰 Gold: {gold_user:,}G | 🎫 Token: {token_user:,}\n"

            if data_p["status"] == "working":
                sisa_waktu = data_p["durasi_detik"] - (sekarang - data_p["mula_kerja"])
                if sisa_waktu <= 0:
                    teks += "Status: [ ✅ SELESAI BEKERJA ]\n"
                else:
                    teks += f"Status: [ ⛏️ SEDANG BEKERJA ({int(sisa_waktu // 3600)}j {int((sisa_waktu % 3600) // 60)}m) ]\n"
            else:
                teks += "Status: [ 💤 MENGANGGUR ]\n"

            teks += "----------------------------------------\n"
            teks += f"🍀 Keberuntungan (Lvl {lvl_luck}) — Efek: {luck_pct}%\n"
            teks += f"   {bar_l}\n\n"
            teks += f"🎒 Target Hasil (Lvl {lvl_jumlah}) — Efek: ~{kapasitas_item} Item\n"
            teks += f"   {bar_j}\n\n"
            teks += f"⏱️ Durasi Kerja (Lvl {lvl_durasi}) — Efek: {teks_durasi}\n"
            teks += f"   {bar_d}\n\n"
            teks += f"💎 Gain (Lvl {lvl_gain}) — Efek: +{token_per_klaim} Token/klaim\n"
            teks += f"   {bar_g}\n"
            teks += "----------------------------------------\n"
            teks += "💡 Command:\n"
            teks += f"💰 Harga standar sewa: {biaya_standar} Gold\n"
            teks += "• Miu pekerja sewa <nominal/all>  (contoh: Miu sewa 100)\n"
            teks += "• Miu pekerja klaim\n"
            teks += "• Miu pekerja upgrade <luck/jumlah/durasi/gain> <jumlah/all>\n"
            teks += "```"

            return await ctx.send(teks)

        aksi = aksi.lower()

        # ----------------------------------------------------
        # MENU SEWA
        # ----------------------------------------------------
        if aksi in ["sewa", "mulai", "start"]:
            if data_p["status"] == "working":
                return await ctx.send("Eits, pekerjamu kan lagi di lapangan! Tunggu dia selesai dan klaim dulu. 🔨💤")

            teks_standar = format_durasi(durasi_menit * 60)
            info_standar = (
                f"💡 Harga standar kamu: **{biaya_standar} Gold** = kerja **{teks_standar}** & **{kapasitas_item} item**.\n"
                f"Bayar lebih/kurang dari itu, durasi & hasilnya ikut menyesuaikan."
            )

            nominal_teks = (argumen or "").strip().replace(".", "").replace(",", "")
            sewa_all = nominal_teks.lower() == "all"
            if not sewa_all and (not nominal_teks.isdigit() or int(nominal_teks) <= 0):
                return await ctx.send(
                    f"⚠️ Sewa pekerja harus pakai nominal ya!\n"
                    f"Contoh: `Miu sewa 100`, `Miu sewa {biaya_standar}`, atau `Miu sewa all` (stat penuh)\n\n{info_standar}"
                )

            # "all" = sewa dengan stat maksimal yang dimiliki sekarang (durasi & hasil penuh = harga standar)
            nominal = biaya_standar if sewa_all else int(nominal_teks)
            rasio = nominal / biaya_standar

            # Batas bawah: nominal minimal supaya hasilnya paling sedikit 1 item
            nominal_min = max(1, math.ceil(biaya_standar * 0.5 / kapasitas_item))
            # Batas atas: durasi maksimal 24 jam
            nominal_maks = int(biaya_standar * BATAS_MAKS_DURASI_MENIT / durasi_menit)

            if nominal < nominal_min:
                return await ctx.send(f"Nominalnya kekecilan! Minimal **{nominal_min} Gold** biar pekerjamu bawa pulang minimal 1 item. 🤏\n\n{info_standar}")
            if nominal > nominal_maks:
                return await ctx.send(f"Kebanyakan! Maksimal sewa **{nominal_maks} Gold** (durasi paling lama 24 jam). 😅\n\n{info_standar}")
            if gold_user < nominal:
                return await ctx.send(f"Gold kamu gak cukup! Kamu punya **{gold_user} Gold**, mau bayar **{nominal} Gold**. 💸")

            # Durasi, jumlah item, dan token menyesuaikan nominal yang dibayar
            durasi_detik_sewa = max(1, int(durasi_menit * 60 * rasio))
            item_sewa = int(kapasitas_item * rasio + 0.5)
            token_sewa = int(token_per_klaim * rasio + 0.5)

            user_stats[user_id]["gold"] -= nominal
            data_p["mula_kerja"] = sekarang
            data_p["durasi_detik"] = durasi_detik_sewa
            data_p["kapasitas_sewa"] = item_sewa
            data_p["token_sewa"] = token_sewa
            data_p["status"] = "working"
            save_data(user_stats)

            catatan = "stat penuh (all)" if sewa_all else "harga standar" if nominal == biaya_standar else f"{rasio * 100:.0f}% dari harga standar"
            return await ctx.send(
                f"👷‍♂️ **Pekerja berangkat!** Dia bakal kerja selama **{format_durasi(durasi_detik_sewa)}** "
                f"(Dibayar **{nominal} Gold 💰** — {catatan}).\n"
                f"Hasil nanti: **{item_sewa} item** + **{token_sewa} Token**. Selamat bersantai! ⛏️"
            )

        # ----------------------------------------------------
        # MENU KLAIM
        # ----------------------------------------------------
        if aksi in ["klaim", "claim", "panen"]:
            if data_p["status"] != "working":
                return await ctx.send("Pekerjamu belum disewa! Ketik `Miu pekerja sewa` dulu. 😴")

            waktu_berjalan = sekarang - data_p["mula_kerja"]
            if waktu_berjalan < data_p["durasi_detik"]:
                sisa = data_p["durasi_detik"] - waktu_berjalan
                return await ctx.send(
                    f"Sabar! Pekerjamu masih kerja. Tunggu **{int(sisa // 3600)}j {int((sisa % 3600) // 60)}m {int(sisa % 60)}s** lagi. ⏳"
                )

            item_umum = [i for i in POOL_HADIAH if i[1] != "🍀"]
            item_bagus = [i for i in POOL_HADIAH if i[0] in ["Rare", "Epic", "Legendary", "Mythic"]]

            if not item_umum:
                return await ctx.send("Pool hadiah kosong, hubungi admin bot! ⚠️")

            daftar_item = [i[1] for i in item_umum]
            peluang_base = [i[2] for i in item_umum]
            daftar_bagus = [i[1] for i in item_bagus]
            peluang_bagus = [i[2] for i in item_bagus]

            # Hasil sesuai nominal sewa (pekerja yang disewa sebelum update ini pakai stat sekarang)
            item_klaim = data_p.get("kapasitas_sewa", kapasitas_item)
            token_klaim = data_p.get("token_sewa", token_per_klaim)

            hasil_dapat = []
            for _ in range(item_klaim):
                if daftar_bagus and random.randint(1, 100) <= luck_pct:
                    item_pick = random.choices(daftar_bagus, weights=peluang_bagus, k=1)[0]
                else:
                    item_pick = random.choices(daftar_item, weights=peluang_base, k=1)[0]
                hasil_dapat.append(item_pick)

            user_stats[user_id]["inventory"].extend(hasil_dapat)
            catat_dapat(user_stats[user_id], hasil_dapat)
            user_stats[user_id]["worker_token"] = user_stats[user_id].get("worker_token", 0) + token_klaim
            data_p["status"] = "idle"
            data_p.pop("kapasitas_sewa", None)
            data_p.pop("token_sewa", None)
            save_data(user_stats)

            rekap = {}
            for it in hasil_dapat:
                rekap[it] = rekap.get(it, 0) + 1
            teks_rekap = " ".join([f"{emoji}x{jml}" for emoji, jml in rekap.items()])

            return await ctx.send(
                f"📦 **HASIL KERJA DIKLAIM!**\n"
                f"Pekerjamu membawa pulang **{item_klaim} item**:\n\n"
                f"{teks_rekap}\n\n"
                f"🎫 Bonus: **+{token_klaim} Token** (Gain Lvl {lvl_gain})\n"
                f"Item sudah tersimpan di tasmu! 🎒"
            )

        # ----------------------------------------------------
        # MENU UPGRADE
        # ----------------------------------------------------
        if aksi in ["upgrade", "up"]:
            if not argumen:
                return await ctx.send(
                    "Kurang argumen! Ketik `Miu pekerja upgrade <stat> <jumlah/all>`.\n"
                    "Stat: `luck`, `jumlah`, `durasi`, atau `gain`"
                )
            parts = argumen.lower().split()
            if len(parts) < 2:
                return await ctx.send("Kurang tokennya! Ketik `Miu pekerja upgrade <stat> <jumlah/all>`.")

            stat, jumlah_arg = parts[0], parts[1]
            if stat in ["luck", "keberuntungan", "hoki"]:
                k_lvl, k_exp, nama_stat = "lvl_keberuntungan", "exp_keberuntungan", "Keberuntungan"
            elif stat in ["jumlah", "kapasitas"]:
                k_lvl, k_exp, nama_stat = "lvl_jumlah", "exp_jumlah", "Jumlah Item"
            elif stat in ["durasi", "waktu"]:
                k_lvl, k_exp, nama_stat = "lvl_durasi", "exp_durasi", "Durasi Kerja"
            elif stat in ["gain", "token"]:
                k_lvl, k_exp, nama_stat = "lvl_gain", "exp_gain", "Gain"
            else:
                return await ctx.send("Stat tidak valid! Pilih: `luck`, `jumlah`, `durasi`, atau `gain`.")

            token_pakai = token_user if jumlah_arg == "all" else (int(jumlah_arg) if jumlah_arg.isdigit() else 0)
            if token_pakai <= 0:
                return await ctx.send("Mana bisa upgrade pakai 0 token atau format salah!")
            if token_user < token_pakai:
                return await ctx.send(f"Token kamu kurang! (Punya: {token_user} Token, butuh: {token_pakai})")

            lvl, exp = data_p.get(k_lvl, 1), data_p.get(k_exp, 0)
            if lvl >= MAX_LEVEL:
                return await ctx.send(f"Stat `{nama_stat}` sudah **Level MAX ({MAX_LEVEL})**! 🔥")

            token_sisa, lvl_awal = token_pakai, lvl

            while token_sisa > 0 and lvl < MAX_LEVEL:
                butuh = (lvl * EXP_PER_LEVEL) - exp
                if token_sisa >= butuh:
                    token_sisa -= butuh
                    lvl += 1
                    exp = 0
                else:
                    exp += token_sisa
                    token_sisa = 0

            # Kalau sudah mentok level 100, sisa token tidak ikut terpotong
            token_terpakai = token_pakai - token_sisa

            data_p[k_lvl], data_p[k_exp] = lvl, exp
            user_stats[user_id]["worker_token"] -= token_terpakai
            save_data(user_stats)

            persen = hitung_persen(exp, lvl)

            if lvl > lvl_awal:
                await ctx.send(
                    f"⚙️ **UPGRADE BERHASIL!**\n"
                    f"Stat `{nama_stat}` naik dari **Level {lvl_awal}** ke **Level {lvl} ({persen}%)**!\n"
                    f"Terpakai {token_terpakai} Token 🎫"
                )
            else:
                await ctx.send(
                    f"⚙️ **UPGRADE BERHASIL!**\n"
                    f"Stat `{nama_stat}` sekarang **Level {lvl} ({persen}%)**!\n"
                    f"Terpakai {token_terpakai} Token 🎫"
                )
            return

        # ----------------------------------------------------
        # AKSI TIDAK DIKENAL
        # ----------------------------------------------------
        await ctx.send("Aksi tidak dikenal! Coba: `sewa`, `klaim`, atau `upgrade`. Ketik `Miu pekerja` untuk lihat menu.")


async def setup(bot):
    await bot.add_cog(Pekerja(bot))