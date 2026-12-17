import discord
from discord.ext import commands

WARNA = discord.Color.pink()


def embed_help():
    e = discord.Embed(
        title="✨ Panduan Miu",
        description="Ketik `Miu <command>` untuk pakai! `all` = semua, contoh: `Miu jual 1 all`.",
        color=WARNA
    )
    e.set_footer(text="Miu si femboy imut | Total Daily = bonus makin gede!")

    e.add_field(
        name="📊 Profil & Daily",
        value=(
            "`Miu profil` = cek stats\n"
            "`Miu daily` = claim 150G (bonus di hari ke-7/14/30/50/100)\n"
            "`Miu streak` = cek streak & target\n"
            "`Miu tf @user <jumlah>` = kirim Gold"
        ),
        inline=False
    )
    e.add_field(
        name="🎲 Gacha & Item",
        value=(
            "`Miu g` = gacha, tarik item (20G)\n"
            "`Miu tas` = cek inventory (ID item ada di samping item)\n"
            "`Miu cek <id>` = detail item: harga Gold/Token & total didapat\n"
            "`Miu jual <id> [jumlah/all]` = jual item (bisa juga `jual ungu`, `jual all`)\n"
            "`Miu tukar <id> [jumlah/all]` = tukar item jadi Token (bisa juga `tukar ungu`, `tukar all`)\n"
            "`Miu harga <id>` = cek harga jual"
        ),
        inline=False
    )
    e.add_field(
        name="⚡ Buff & Quest",
        value=(
            "`Miu pakai <id>` = pakai buff: ⭐🌟✨ luck naik, ⚡🚀🔥 hasil gacha x2/x3/x5 (bisa di-combo)\n"
            "`Miu pakai 20 all` = buka semua peti 🎁\n"
            "`Miu q` = quest harian (hadiah 🎁)"
        ),
        inline=False
    )
    e.add_field(
        name="🪙 Judi & Pekerja",
        value=(
            "`Miu judi <jumlah/all>` = main Head/Tail (x2-x10)\n"
            "`Miu pekerja` = cek status\n"
            "`Miu sewa <nominal/all>` = suruh kerja (durasi & hasil ikut nominal)\n"
            "`Miu pekerja klaim` = ambil hasil\n"
            "`Miu pekerja upgrade <stat> <jumlah/all>` = upgrade pakai Token"
        ),
        inline=False
    )
    e.add_field(
        name="⚔️ Prajurit & Battle",
        value=(
            "`Miu shop` / `Miu buy <slot>` = beli prajurit harian\n"
            "`Miu prajurit` / `Miu team` = lihat koleksi & tim aktif\n"
            "`Miu equip <id>` / `Miu unequip <id>` = atur anggota tim (maks 3)\n"
            "`Miu battle [@user]` = lawan NPC (streak) atau tantang teman PvP\n"
            "`Miu help battle` = panduan battle lengkap"
        ),
        inline=False
    )
    e.add_field(
        name="🏆 Leaderboard",
        value=(
            "`Miu lb` = pilih kategori\n"
            "`Miu topgold` / `toplevel` / `toptoken` / `topstreak` = peringkat spesifik"
        ),
        inline=False
    )
    e.add_field(
        name="⏰ Timer & Lainnya",
        value=(
            "`buat timer <angka> detik/menit/jam` = set alarm\n"
            "`Miu p` = cek ping bot"
        ),
        inline=False
    )
    e.add_field(
        name="🛠️ Admin",
        value=(
            "`Miu prefix <baru>` = ganti prefix\n"
            "`Miu hapus <jumlah>` = hapus pesan\n"
            "`Miu disable` / `Miu enable` = matikan / nyalakan fitur di channel ini (pakai tombol, atau `Miu disable gacha`, `Miu disable all`)"
        ),
        inline=False
    )
    return e


def embed_help_battle():
    e = discord.Embed(
        title="⚔️ Panduan Battle Miu",
        description="Beli prajurit, pasang ke tim, lalu bertarung!",
        color=WARNA
    )
    e.add_field(
        name="🚀 Cara Mulai",
        value=(
            "1. `Miu shop` = lihat 5 prajurit (reset jam 00:00 WIB)\n"
            "2. `Miu buy <slot>` = beli\n"
            "3. `Miu prajurit` = lihat ID prajurit\n"
            "4. `Miu equip <id>` = masukkan ke tim (maks 3)\n"
            "5. `Miu battle` = lawan NPC, `Miu battle @teman` = PvP"
        ),
        inline=False
    )
    e.add_field(
        name="🎖️ Harga & Tim",
        value=(
            "⚪ Common 500G • 🔵 Rare 1.500G\n"
            "🟣 Epic 7.500G • 🟡 Legendary 50.000G\n"
            "`Miu team` = cek tim • `Miu unequip <id>` = keluarkan"
        ),
        inline=False
    )
    e.add_field(
        name="🧠 Cara Bertarung (otomatis)",
        value=(
            "Semua prajurit yang hidup menyerang tiap ronde, SPD tertinggi duluan\n"
            "🛡️ Tank = diincar duluan\n"
                        "✨ Tiap prajurit punya jurus sendiri di giliran ke-3, 6, 9 dst. (lihat `Miu shop` / `Miu prajurit`)\n"
            "Lewat 30 ronde: sisa HP (%) terbesar menang"
        ),
        inline=False
    )
    e.add_field(
        name="🎁 Hadiah",
        value=(
            "PvP menang: 100G (5x per hari)\n"
            "NPC menang: 50G + 10G per streak (20x per hari)\n"
            "EXP: menang 50, seri 30, kalah 20 (menang NPC: +5 per streak)\n"
            "Level maks 50, tiap level HP/ATK/DEF +5%\n"
            "Jeda antar battle 15 detik"
        ),
        inline=False
    )
    return e


def embed_owner():
    e = discord.Embed(title="👑 Command Owner", description="Khusus owner bot.", color=discord.Color.gold())
    e.add_field(
        name="Command",
        value=(
            "`Miu givegold @user <jumlah>` = kasih Gold (minus = kurangi)\n"
            "`Miu giveitem @user <id> [jumlah]` = kasih item / buff"
        ),
        inline=False
    )
    e.add_field(
        name="Hak owner",
        value="Bisa pakai semua command di server mana pun, termasuk command admin dan fitur yang dimatikan.",
        inline=False
    )
    return e


class HelpCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["bantuan", "panduan"])
    async def help(self, ctx, *, topik: str = None):
        # "Miu help own" hanya untuk owner bot. Selain owner, dianggap topik biasa (tidak ketahuan ada).
        if topik and topik.strip().lower() == "own" and await self.bot.is_owner(ctx.author):
            return await ctx.send(embed=embed_owner())
        if topik and topik.strip().lower() in ("battle", "pvp", "prajurit"):
            return await ctx.send(embed=embed_help_battle())
        await ctx.send(embed=embed_help())

    @commands.command(aliases=["cmd"])
    async def commands(self, ctx):
        """Daftar command singkat"""
        await ctx.send(
            "**📋 Command Miu:**\n"
            "`profil`, `daily`, `streak`, `tf`\n"
            "`gacha`, `tas`, `cek`, `jual`, `harga`, `tukar`, `pakai`\n"
            "`pekerja`, `sewa`, `judi`, `quest`\n"
            "`shop`, `buy`, `prajurit`, `team`, `equip`, `unequip`, `battle`\n"
            "`leaderboard`, `topgold`, `toplevel`, `toptoken`, `topstreak`, `ping`\n"
            "`prefix`, `hapus`, `disable`, `enable`\n\n"
            "Ketik `Miu help` buat contoh pemakaian."
        )

async def setup(bot):
    await bot.add_cog(HelpCog(bot))
