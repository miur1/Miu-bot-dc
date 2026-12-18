import asyncio
import random
import re
import time

import discord
from discord.ext import commands

from db import load_data, save_data
from utils import prajurit as P
from utils.battle_engine import simulasi

HADIAH_PVP = 100       # Gold pemenang PvP
BATAS_PVP = 5          # kemenangan PvP berhadiah per hari
HADIAH_NPC = 50        # Gold dasar lawan NPC (+10 per streak, tanpa batas)
BATAS_NPC = 20         # kemenangan NPC berhadiah Gold per hari
COOLDOWN = 15          # detik jeda setelah battle selesai
EXP_DASAR = {"menang": 50, "kalah": 20, "seri": 30}
DURASI = 10            # total detik tampilan battle
MAKS_ADEGAN = 4


def ambil_tim(data, user_id):
    """Daftar (uid, kode, level) tim aktif."""
    _, pr = P.profil(data, user_id)
    return [(uid, pr["koleksi"][uid], P.level_exp(pr, uid)[0]) for uid in pr["tim"]]


def untuk_battle(tim):
    return [(kode, level) for _, kode, level in tim]


def tim_npc(tim, streak):
    """Tim NPC acak: biasanya 3 prajurit, kadang 2 atau 1."""
    jumlah = random.choices([1, 2, 3], weights=[10, 20, 70])[0]
    # Level tetap menyesuaikan pemain, +1 tiap 3 streak
    level = min(round(sum(lv for *_, lv in tim) / len(tim)) + streak // 3, P.LEVEL_MAKS)
    # Prajurit diacak dengan peluang rarity yang sama seperti shop
    nama = list(P.RARITY)
    bobot = [P.RARITY[r]["peluang"] for r in nama]
    hasil = []
    for rarity in random.choices(nama, weights=bobot, k=jumlah):
        pilihan = [k for k, p in P.POOL.items() if p["rarity"] == rarity]
        hasil.append((random.choice(pilihan), level))
    return hasil


def proses_hasil(user_id, tim, hasil, npc):
    """Simpan EXP, streak, dan Gold. Return teks ringkasan."""
    data = load_data()
    user, pr = P.profil(data, user_id)
    streak = pr.get("streak", 0)
    if npc and hasil != "seri":
        streak = streak + 1 if hasil == "menang" else 0
        pr["streak"] = streak

    bonus = streak if npc and hasil == "menang" else 0
    exp = EXP_DASAR[hasil] + 5 * bonus
    naik = []
    for uid, kode, _ in tim:
        level = P.tambah_exp(pr, uid, exp)
        if level:
            naik.append(f"⬆️ {P.POOL[kode]['nama']} Lv.{level}")

    gold = 0
    if hasil == "menang":
        kunci, batas = ("menang_npc", BATAS_NPC) if npc else ("menang", BATAS_PVP)
        catatan = pr.get(kunci, {})
        if catatan.get("tanggal") != P.hari_ini():
            catatan = {"tanggal": P.hari_ini(), "jumlah": 0}
        if catatan["jumlah"] < batas:
            catatan["jumlah"] += 1
            pr[kunci] = catatan
            gold = HADIAH_NPC + 10 * bonus if npc else HADIAH_PVP
            user["gold"] += gold
    save_data(data)

    teks = f"+{exp} EXP" + (f" · +{gold} Gold" if gold else "")
    if npc:
        teks += f" · 🔥 Streak {streak}"
    return "\n".join([teks] + naik)


def highlight(baris, maks=6):
    """Pilih momen penting: KO, pukulan terbesar, lalu skill."""
    def damage(i):
        return int(re.search(r"\*\*-(\d+)\*\*", baris[i]).group(1))

    ko = [i for i, b in enumerate(baris) if "💀" in b]
    terbesar = [max(range(len(baris)), key=damage)]
    skill = sorted((i for i, b in enumerate(baris) if "SKILL" in b), key=damage, reverse=True)
    pilih = list(dict.fromkeys(ko + terbesar + skill))[:maks]
    return "\n".join(baris[i] for i in sorted(pilih))  # tetap urut kejadian


def adegan(ronde):
    """Gabungkan semua ronde jadi paling banyak MAKS_ADEGAN bagian."""
    n = min(MAKS_ADEGAN, len(ronde))
    for i in range(n):
        bagian = ronde[i * len(ronde) // n:(i + 1) * len(ronde) // n]
        awal, akhir = bagian[0]["nomor"], bagian[-1]["nomor"]
        yield {
            "judul": f"Ronde {awal}" if awal == akhir else f"Ronde {awal}-{akhir}",
            "log": highlight([b for r in bagian for b in r["log"].split("\n")]),
            "status": bagian[-1]["status"],
        }


async def animasi(kirim, ronde, nama, hasil):
    """Tampilkan highlight di satu pesan, total sekitar DURASI detik."""
    daftar = list(adegan(ronde))

    def embed(i):
        r = daftar[i]
        e = discord.Embed(title=f"⚔️ {nama[0]} vs {nama[1]} — {r['judul']}",
                          description=r["log"], color=discord.Color.red())
        e.add_field(name=f"🔵 {nama[0]}", value=r["status"][0])
        e.add_field(name=f"🔴 {nama[1]}", value=r["status"][1])
        if i == len(daftar) - 1:
            e.add_field(name="Hasil", value=hasil, inline=False)
            e.color = discord.Color.green()
        return e

    pesan = await kirim(embed(0))
    for i in range(1, len(daftar)):
        await asyncio.sleep(DURASI / (len(daftar) - 1))
        try:
            await pesan.edit(embed=embed(i))
        except discord.NotFound:
            return  # pesan dihapus
        except discord.HTTPException:
            continue


class Tantangan(discord.ui.View):
    def __init__(self, cog, penantang, lawan):
        super().__init__(timeout=60)
        self.cog, self.pemain = cog, (penantang, lawan)
        self.selesai = False
        self.pesan = None

    async def interaction_check(self, interaction):
        if interaction.user.id != self.pemain[1].id:
            await interaction.response.send_message("Tantangan ini bukan buat kamu.", ephemeral=True)
            return False
        if self.selesai:  # cegah klik dobel
            await interaction.response.defer()
            return False
        return True

    async def on_timeout(self):
        if not self.selesai and self.pesan:
            await self.pesan.edit(content="⌛ Tantangan kedaluwarsa.", view=None)

    @discord.ui.button(label="Accept", style=discord.ButtonStyle.success, emoji="⚔️")
    async def terima(self, interaction, button):
        ids = {p.id for p in self.pemain}
        if any(self.cog.sisa_cooldown(i) for i in ids):
            return await interaction.response.send_message("⏳ Masih cooldown, coba Accept lagi sebentar.", ephemeral=True)
        self.selesai = True
        self.stop()
        if ids & self.cog.sibuk:
            return await interaction.response.edit_message(content="Salah satu pemain masih bertarung.", view=None)
        data = load_data()
        tim = [ambil_tim(data, p.id) for p in self.pemain]
        if not all(tim):
            return await interaction.response.edit_message(content="Ada tim yang kosong, battle batal.", view=None)
        self.cog.sibuk |= ids
        try:
            await self.jalankan(interaction, tim)
        finally:
            self.cog.sibuk -= ids
            for i in ids:
                self.cog.selesai_terakhir[i] = time.monotonic()

    @discord.ui.button(label="Decline", style=discord.ButtonStyle.danger)
    async def tolak(self, interaction, button):
        self.selesai = True
        self.stop()
        await interaction.response.edit_message(content=f"{self.pemain[1].display_name} menolak.", view=None)

    async def jalankan(self, interaction, tim):
        # Hasil dihitung dan disimpan dulu; animasi hanya tampilan
        menang, ronde = simulasi(*map(untuk_battle, tim))
        baris = ["🤝 Seri!" if menang is None else f"🏆 {self.pemain[menang].mention} menang!"]
        for i, p in enumerate(self.pemain):
            status = "seri" if menang is None else ("menang" if i == menang else "kalah")
            baris.append(f"**{p.display_name}**: {proses_hasil(p.id, tim[i], status, npc=False)}")

        async def kirim(e):
            await interaction.response.edit_message(content=None, embed=e, view=None)
            return interaction.message

        await animasi(kirim, ronde, [p.display_name for p in self.pemain], "\n".join(baris)[:1024])


class Battle(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.sibuk = set()
        self.selesai_terakhir = {}

    @commands.command()
    @commands.guild_only()
    async def battle(self, ctx, lawan: discord.Member = None):
        sisa = self.sisa_cooldown(ctx.author.id)
        if sisa:
            return await ctx.send(f"⏳ Cooldown, tunggu {sisa} detik lagi.")
        if lawan is None:  # tanpa mention = lawan NPC
            return await self.lawan_npc(ctx)
        if lawan.bot or lawan == ctx.author:
            return await ctx.send(f"Pakai: `{ctx.clean_prefix}battle @teman` atau `{ctx.clean_prefix}battle` (NPC).")
        data = load_data()
        if not ambil_tim(data, ctx.author.id):
            return await ctx.send(f"Timmu kosong. `{ctx.clean_prefix}equip <id>` dulu.")
        if not ambil_tim(data, lawan.id):
            return await ctx.send(f"{lawan.display_name} belum punya tim.")
        view = Tantangan(self, ctx.author, lawan)
        view.pesan = await ctx.send(f"{lawan.mention}, kamu ditantang {ctx.author.mention}!", view=view)

    def sisa_cooldown(self, user_id):
        lewat = time.monotonic() - self.selesai_terakhir.get(user_id, -COOLDOWN)
        return int(COOLDOWN - lewat) + 1 if lewat < COOLDOWN else 0

    async def lawan_npc(self, ctx):
        uid = ctx.author.id
        data = load_data()
        tim = ambil_tim(data, uid)
        if not tim:
            return await ctx.send(f"Timmu kosong. `{ctx.clean_prefix}equip <id>` dulu.")
        if uid in self.sibuk:
            return await ctx.send("Kamu masih bertarung.")
        self.sibuk.add(uid)
        try:
            streak = P.profil(data, uid)[1].get("streak", 0)
            menang, ronde = simulasi(untuk_battle(tim), tim_npc(tim, streak))
            status = "seri" if menang is None else ("menang" if menang == 0 else "kalah")
            judul = {"menang": "🏆 Kamu menang!", "kalah": "💀 Kamu kalah!", "seri": "🤝 Seri!"}[status]
            hasil = f"{judul}\n{proses_hasil(uid, tim, status, npc=True)}"

            async def kirim(e):
                return await ctx.send(embed=e)

            await animasi(kirim, ronde, [ctx.author.display_name, "NPC"], hasil)
        finally:
            self.sibuk.discard(uid)
            self.selesai_terakhir[uid] = time.monotonic()

    @battle.error
    async def battle_error(self, ctx, error):
        if isinstance(error, commands.MemberNotFound):
            await ctx.send("Member tidak ditemukan, coba mention orangnya.")
        elif isinstance(error, commands.CheckFailure):
            return  # fitur dimatikan, dll. sudah ditangani cog Admin
        else:
            asli = getattr(error, "original", error)
            try:
                await ctx.send(f"⚠️ Battle error: `{type(asli).__name__}: {str(asli)[:300]}`")
            except Exception:
                pass
            raise error


async def setup(bot):
    await bot.add_cog(Battle(bot))
