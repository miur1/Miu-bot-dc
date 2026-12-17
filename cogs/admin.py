import discord
import json
import os
import re
from discord.ext import commands
from utils.catat import catat_dapat
from db import load_data, save_data
from utils.items import ID_ITEM  # Membaca semua list item & buff

PREFIX_FILE = "data/prefixes.json"

def load_prefixes():
    if os.path.exists(PREFIX_FILE):
        with open(PREFIX_FILE, "r") as f:
            return json.load(f)
    return {}

def save_prefixes(data):
    with open(PREFIX_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ==========================================
# FITUR DISABLE / ENABLE (per CHANNEL)
# ==========================================
DISABLED_FILE = "data/disabled.json"

# nama aksi -> (emoji, daftar command yang ikut dimatikan)
AKSI = {
    "gacha": ("🎲", ["gacha"]),
    "tas": ("🎒", ["tas"]),
    "cek": ("🔎", ["cek"]),
    "jual": ("💰", ["jual", "price"]),
    "tukar": ("🎫", ["tukar"]),
    "pakai": ("✨", ["pakai_buff"]),
    "pekerja": ("👷", ["pekerja", "sewa"]),
    "daily": ("📅", ["daily", "streak"]),
    "profil": ("🪪", ["profil"]),
    "tf": ("💸", ["transfer"]),
    "judi": ("🎰", ["coinflip"]),
    "quest": ("📜", ["quest"]),
    "leaderboard": ("🏆", ["leaderboard", "topgold", "toplevel", "toptoken", "topstreak"]),
    "battle": ("⚔️", ["battle", "shop", "buy", "prajurit", "team", "equip", "unequip"]),
}

# nama lain yang boleh diketik: Miu disable inv, Miu disable lb, dst
ALIAS_AKSI = {
    "gc": "gacha", "g": "gacha", "inv": "tas", "inventory": "tas", "check": "cek",
    "harga": "jual", "convert": "tukar", "cv": "tukar", "use": "pakai",
    "sewa": "pekerja", "worker": "pekerja", "wr": "pekerja", "streak": "daily",
    "profile": "profil", "transfer": "tf", "kirim": "tf", "bagi": "tf",
    "bet": "judi", "coinflip": "judi", "q": "quest", "lb": "leaderboard", "top": "leaderboard",
    "pvp": "battle", "shop": "battle", "toko": "battle", "buy": "battle", "prajurit": "battle", "team": "battle", "tim": "battle", "equip": "battle", "unequip": "battle",
}

# command yang TIDAK pernah ikut dimatikan (supaya admin tidak terkunci)
COMMAND_BEBAS = {"disable", "enable", "help", "commands", "ping", "prefix", "hapus", "givegold", "giveitem"}

COMMAND_KE_AKSI = {nama: kunci for kunci, (_, daftar) in AKSI.items() for nama in daftar}


def izin_atau_owner(**izin):
    """Seperti has_permissions, tapi OWNER BOT selalu lolos (di server mana pun)."""
    async def predicate(ctx):
        if await ctx.bot.is_owner(ctx.author):
            return True
        return await commands.has_permissions(**izin).predicate(ctx)
    return commands.check(predicate)


class FiturDimatikan(commands.CheckFailure):
    def __init__(self, aksi):
        self.aksi = aksi
        super().__init__(f"Fitur {aksi} dimatikan")


def load_disabled():
    if os.path.exists(DISABLED_FILE):
        try:
            with open(DISABLED_FILE, "r") as f:
                mentah = json.load(f)
            return {gid: set(daftar) & set(AKSI) for gid, daftar in mentah.items()}
        except (json.JSONDecodeError, OSError, AttributeError, TypeError):
            return {}
    return {}


def save_disabled(data):
    tmp = DISABLED_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump({gid: sorted(daftar) for gid, daftar in data.items() if daftar}, f, indent=4)
    os.replace(tmp, DISABLED_FILE)


def teks_status(mati):
    aktif = [f"{AKSI[k][0]} {k}" for k in AKSI if k not in mati]
    mati_list = [f"{AKSI[k][0]} {k}" for k in AKSI if k in mati]
    return (
        "✅ **Aktif:** " + (", ".join(aktif) if aktif else "-") + "\n"
        "🚫 **Dimatikan:** " + (", ".join(mati_list) if mati_list else "-")
    )


class PanelFitur(discord.ui.View):
    """Panel tombol: klik fitur yang mau dimatikan/dinyalakan. Tombol 'Semua' = semuanya."""
    def __init__(self, cog, channel_id, mode):
        super().__init__(timeout=120)
        self.cog = cog
        self.guild_id = str(channel_id)  # (nama lama) sebenarnya ID CHANNEL
        self.mode = mode  # "disable" atau "enable"
        self.message = None
        self.bangun()

    def mati_sekarang(self):
        return self.cog.disabled.setdefault(self.guild_id, set())

    def judul(self):
        if self.mode == "disable":
            return "🔧 Matikan Fitur", f"Klik fitur yang mau **dimatikan** di channel <#{self.guild_id}>. Klik **Semua** buat matiin semuanya."
        return "🔧 Nyalakan Fitur", f"Klik fitur yang mau **dinyalakan lagi** di channel <#{self.guild_id}>. Klik **Semua** buat nyalain semuanya."

    def buat_embed(self, catatan=None):
        judul, deskripsi = self.judul()
        e = discord.Embed(title=judul, description=deskripsi + "\n\n" + teks_status(self.mati_sekarang()), color=discord.Color.orange())
        if catatan:
            e.set_footer(text=catatan)
        return e

    def bangun(self):
        self.clear_items()
        mati = self.mati_sekarang()
        for i, (kunci, (emoji, _)) in enumerate(AKSI.items()):
            sedang_mati = kunci in mati
            if self.mode == "disable":
                tombol = discord.ui.Button(label=kunci, emoji=emoji, row=i // 5,
                                           style=discord.ButtonStyle.danger if sedang_mati else discord.ButtonStyle.secondary,
                                           disabled=sedang_mati)
            else:
                tombol = discord.ui.Button(label=kunci, emoji=emoji, row=i // 5,
                                           style=discord.ButtonStyle.success if sedang_mati else discord.ButtonStyle.secondary,
                                           disabled=not sedang_mati)
            tombol.callback = self.buat_callback(kunci)
            self.add_item(tombol)

        if self.mode == "disable":
            semua = discord.ui.Button(label="Semua", emoji="🚫", style=discord.ButtonStyle.danger, row=3, disabled=len(mati) == len(AKSI))
        else:
            semua = discord.ui.Button(label="Semua", emoji="✅", style=discord.ButtonStyle.success, row=3, disabled=len(mati) == 0)
        semua.callback = self.buat_callback("all")
        self.add_item(semua)

    def buat_callback(self, kunci):
        async def callback(interaction: discord.Interaction):
            mati = self.mati_sekarang()
            target = set(AKSI) if kunci == "all" else {kunci}
            if self.mode == "disable":
                mati |= target
                catatan = "Semua fitur dimatikan." if kunci == "all" else f"Fitur {kunci} dimatikan."
            else:
                mati -= target
                catatan = "Semua fitur dinyalakan." if kunci == "all" else f"Fitur {kunci} dinyalakan."
            save_disabled(self.cog.disabled)
            self.bangun()
            await interaction.response.edit_message(embed=self.buat_embed(catatan), view=self)
        return callback

    async def interaction_check(self, interaction: discord.Interaction):
        if await self.cog.bot.is_owner(interaction.user):
            return True
        izin = getattr(interaction.user, "guild_permissions", None)
        if not izin or not izin.administrator:
            await interaction.response.send_message("Cuma administrator yang boleh klik ini! 😝", ephemeral=True)
            return False
        return True

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True
        if self.message:
            try:
                await self.message.edit(view=self)
            except Exception:
                pass


class Admin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.disabled = load_disabled()  # {id_server: {aksi yang dimatikan}}

    # ----- pengecekan global: dijalankan sebelum SETIAP command -----
    async def cek_fitur_aktif(self, ctx):
        if ctx.guild is None or ctx.command is None:
            return True
        if await self.bot.is_owner(ctx.author):
            return True  # owner bot boleh pakai semua command
        nama = ctx.command.name
        if nama in COMMAND_BEBAS:
            return True
        aksi = COMMAND_KE_AKSI.get(nama)
        if aksi:
            kunci_channel = {str(ctx.channel.id)}
            induk = getattr(ctx.channel, "parent_id", None)  # kalau di thread, ikut channel induknya
            if induk:
                kunci_channel.add(str(induk))
            if any(aksi in self.disabled.get(k, set()) for k in kunci_channel):
                raise FiturDimatikan(aksi)
        return True

    async def cog_load(self):
        self.bot.add_check(self.cek_fitur_aktif)

    async def cog_unload(self):
        self.bot.remove_check(self.cek_fitur_aktif)

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        if isinstance(error, FiturDimatikan):
            emoji = AKSI[error.aksi][0]
            await ctx.send(f"🚫 Fitur {emoji} **{error.aksi}** lagi dimatikan sama admin di channel ini.")

    def tentukan_channel(self, ctx, daftar):
        """Pisahkan #channel dari nama fitur. Tanpa #channel = channel tempat command diketik."""
        kata_fitur, id_channel, tidak_ada = [], [], []
        for kata in daftar:
            m = re.fullmatch(r"<#(\d+)>", kata)
            if m:
                if ctx.guild.get_channel_or_thread(int(m.group(1))):
                    id_channel.append(m.group(1))
                else:
                    tidak_ada.append(kata)
            else:
                kata_fitur.append(kata)
        if not id_channel and not tidak_ada:
            id_channel = [str(ctx.channel.id)]
        return list(dict.fromkeys(id_channel)), kata_fitur, tidak_ada

    def parse_aksi(self, daftar):
        """Ubah kata yang diketik jadi kumpulan aksi. Return (aksi, kata_tidak_dikenal)."""
        hasil, salah = set(), []
        for kata in daftar:
            k = kata.lower()
            if k in ("all", "semua"):
                return set(AKSI), []
            k = ALIAS_AKSI.get(k, k)
            if k in AKSI:
                hasil.add(k)
            else:
                salah.append(kata)
        return hasil, salah

    # ----- Miu disable -----
    @commands.command(aliases=["matikan"])
    @commands.guild_only()
    @izin_atau_owner(administrator=True)
    async def disable(self, ctx, *aksi: str):
        """Admin: matikan fitur di CHANNEL ini. Tanpa pilihan = tampil tombol."""
        channel_target, kata_fitur, tidak_ada = self.tentukan_channel(ctx, aksi)
        if tidak_ada:
            return await ctx.send("Channel itu nggak ketemu di server ini 🤔")

        if not kata_fitur:
            if len(channel_target) > 1 or (aksi and channel_target != [str(ctx.channel.id)]):
                return await ctx.send("Sebutin fitur yang mau dimatikan juga ya. Contoh: `Miu disable gacha #channel`")
            view = PanelFitur(self, channel_target[0], "disable")
            view.message = await ctx.send(embed=view.buat_embed(), view=view)
            return

        target, salah = self.parse_aksi(kata_fitur)
        if salah or not target:
            return await ctx.send(f"Fitur `{', '.join(salah)}` nggak dikenal 🤔\nPilihan: `all`, " + ", ".join(f"`{k}`" for k in AKSI))
        for cid in channel_target:
            self.disabled.setdefault(cid, set()).update(target)
        save_disabled(self.disabled)
        daftar = "SEMUA fitur" if target == set(AKSI) else ", ".join(f"{AKSI[k][0]} {k}" for k in sorted(target))
        lokasi = ", ".join(f"<#{c}>" for c in channel_target)
        await ctx.send(f"🚫 Dimatikan di {lokasi}: **{daftar}**\nNyalakan lagi pakai `Miu enable`.")

    @disable.error
    async def disable_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("Eits! Cuma administrator yang boleh matiin fitur Miu! 😝")
        elif isinstance(error, commands.NoPrivateMessage):
            await ctx.send("Command ini cuma bisa dipakai di dalam server ya!")

    # ----- Miu enable -----
    @commands.command(aliases=["nyalakan"])
    @commands.guild_only()
    @izin_atau_owner(administrator=True)
    async def enable(self, ctx, *aksi: str):
        """Admin: nyalakan lagi fitur di CHANNEL ini. Tanpa pilihan = tampil tombol."""
        channel_target, kata_fitur, tidak_ada = self.tentukan_channel(ctx, aksi)
        if tidak_ada:
            return await ctx.send("Channel itu nggak ketemu di server ini 🤔")

        if not kata_fitur:
            if len(channel_target) > 1 or (aksi and channel_target != [str(ctx.channel.id)]):
                return await ctx.send("Sebutin fitur yang mau dinyalakan juga ya. Contoh: `Miu enable gacha #channel`")
            view = PanelFitur(self, channel_target[0], "enable")
            view.message = await ctx.send(embed=view.buat_embed(), view=view)
            return

        target, salah = self.parse_aksi(kata_fitur)
        if salah or not target:
            return await ctx.send(f"Fitur `{', '.join(salah)}` nggak dikenal 🤔\nPilihan: `all`, " + ", ".join(f"`{k}`" for k in AKSI))
        for cid in channel_target:
            self.disabled.setdefault(cid, set()).difference_update(target)
        save_disabled(self.disabled)
        daftar = "SEMUA fitur" if target == set(AKSI) else ", ".join(f"{AKSI[k][0]} {k}" for k in sorted(target))
        lokasi = ", ".join(f"<#{c}>" for c in channel_target)
        await ctx.send(f"✅ Dinyalakan lagi di {lokasi}: **{daftar}**")

    @enable.error
    async def enable_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("Eits! Cuma administrator yang boleh nyalain fitur Miu! 😝")
        elif isinstance(error, commands.NoPrivateMessage):
            await ctx.send("Command ini cuma bisa dipakai di dalam server ya!")

    @commands.command()
    @izin_atau_owner(administrator=True)
    async def prefix(self, ctx, *, new_prefix: str = None):
        if not new_prefix:
            return await ctx.send("Eh, prefix barunya apa? Kasih tau dong! Contoh: `Miu prefix !` 🧐")

        server_prefixes = load_prefixes()
        server_prefixes[str(ctx.guild.id)] = new_prefix
        save_prefixes(server_prefixes)
        await ctx.send(f"Bip boop! ✨ Prefix di server ini berhasil diubah jadi `{new_prefix}`\nSekarang panggil aku pakai `{new_prefix}profil` ya!")

    @prefix.error
    async def prefix_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("Eits! Cuma admin server yang boleh ganti nama panggilan Miu! 😝")

    @commands.command()
    @izin_atau_owner(manage_messages=True)
    async def hapus(self, ctx, jumlah: int):
        if jumlah > 100:
            return await ctx.send("Waduh, kebanyakan! Maksimal hapus 100 pesan aja ya sekali jalan. 😵")

        deleted = await ctx.channel.purge(limit=jumlah + 1)
        notif = await ctx.send(f"🧹 Bip boop! Miu udah menyingkirkan {len(deleted) - 1} pesan buat kamu.")
        await notif.delete(delay=5)

    @hapus.error
    async def hapus_error(self, ctx, error):
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("Eh, kasih tau dong berapa pesan yang mau dihapus! Contoh: `Miu hapus 10` 🧐")
        elif isinstance(error, commands.MissingPermissions):
            await ctx.send("Eits, kamu nggak punya izin buat hapus pesan di server ini! 😝")
        elif isinstance(error, commands.BadArgument):
            await ctx.send("Jumlah pesannya harus pakai angka ya, jangan pakai huruf!")

    # ==========================================
    # COMMAND GIVE GOLD (OWNER ONLY)
    # ==========================================
    @commands.command(name="givegold")
    @commands.is_owner()
    async def givegold(self, ctx, member: discord.Member, amount: int):
        """Khusus Owner: Memberikan Gold ke player tertentu"""
        user_stats = load_data()
        user_id = str(member.id)
        
        if user_id not in user_stats:
            user_stats[user_id] = {"xp": 0, "level": 1, "gold": 0, "inventory": [], "last_daily": 0}
            
        user_stats[user_id]["gold"] += amount
        save_data(user_stats)
        
        await ctx.send(f"👑 **Owner Command!** Berhasil menyuntikkan **{amount} Gold** ke kantong {member.mention}! 💰")

    @givegold.error
    async def givegold_error(self, ctx, error):
        if isinstance(error, commands.NotOwner):
            await ctx.send("Loh, kamu siapa? Command ini cuma boleh dipakai sama Masterku ya! 😝")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("Formatnya salah! Contoh: `Miu givegold @player 1000`")

    # ==========================================
    # COMMAND GIVE ITEM DENGAN ID (OWNER ONLY)
    # ==========================================
    @commands.command(name="giveitem")
    @commands.is_owner()
    async def giveitem(self, ctx, member: discord.Member, item_id: str, jumlah: int = 1):
        """Khusus Owner: Memberikan item/buff berdasarkan ID ke player"""
        if item_id not in ID_ITEM:
            return await ctx.send(f"❌ Item dengan ID `{item_id}` gak terdaftar di `items.py` ataupun `buffs.py`! Cek lagi angkanya.")

        item_emoji = ID_ITEM[item_id]

        user_stats = load_data()
        user_id = str(member.id)
        
        if user_id not in user_stats:
            user_stats[user_id] = {"xp": 0, "level": 1, "gold": 0, "inventory": [], "last_daily": 0}
            
        for _ in range(jumlah):
            user_stats[user_id]["inventory"].append(item_emoji)
            catat_dapat(user_stats[user_id], [item_emoji])
            
        save_data(user_stats)
        
        await ctx.send(f"👑 **Owner Command!** Berhasil mengirim **{jumlah}x {item_emoji}** (ID: `{item_id}`) ke tas {member.mention}! 🎁")

    @giveitem.error
    async def giveitem_error(self, ctx, error):
        if isinstance(error, commands.NotOwner):
            await ctx.send("Loh, kamu siapa? Command ini cuma boleh dipakai sama Masterku ya! 😝")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("Formatnya salah! Contoh: `Miu giveitem @player 13 5` (ID 13 = ⚡) atau `Miu giveitem @player 7 1` (ID 7 = 👑)")

async def setup(bot):
    await bot.add_cog(Admin(bot))
