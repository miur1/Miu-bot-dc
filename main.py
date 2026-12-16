import os
import sys
import json
import discord
from discord.ext import commands
from keep_alive import keep_alive

# Baca file .env kalau ada (hosting panel menyimpan token di sini)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ==========================================
# 0. VALIDASI ENV VARS
# ==========================================
missing = [k for k in ("DISCORD_TOKEN",) if not os.getenv(k)]
if missing:
    sys.exit(f"[ERROR] Environment variable(s) belum diset: {', '.join(missing)}")

# ==========================================
# 1. SETUP PREFIX DINAMIS
# ==========================================
PREFIX_FILE = "data/prefixes.json"

def load_prefixes():
    if os.path.exists(PREFIX_FILE):
        with open(PREFIX_FILE, "r") as f:
            return json.load(f)
    return {}

def get_prefix(bot, message):
    prefixes = ["Miu "] # Prefix default
    if message.guild:
        server_prefixes = load_prefixes()
        custom_prefix = server_prefixes.get(str(message.guild.id))
        if custom_prefix and custom_prefix != "Miu ":
            prefixes.append(custom_prefix)
    return prefixes

# ==========================================
# 2. SET OWNER ID (GANTI PAKAI ID KAMU!)
# ==========================================
OWNER_ID = 813600390524174386  # <-- GANTI DENGAN ID DISCORD KAMU YANG BENAR!
# ==========================================

# ==========================================
# 3. CLASS BOT UTAMA (AUTO-LOADER COGS)
# ==========================================
class MiuBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix=get_prefix, intents=intents, case_insensitive=True)
        self.remove_command("help") # Hapus help bawaan
        
        # ===== SET OWNER ID =====
        self.owner_ids = {OWNER_ID}  # Bisa tambah lebih: {123, 456, 789}
        # ========================
    
    # setup_hook berjalan otomatis sebelum bot terhubung ke Discord
    async def setup_hook(self):
        print("Memuat file-file Cogs...")
        print(f"👑 Owner ID yang diset: {self.owner_ids}")
        
        # Otomatis membaca semua file .py di dalam folder cogs/
        for filename in os.listdir('./cogs'):
            if filename.endswith('.py') and not filename.startswith('__'):
                try:
                    await self.load_extension(f'cogs.{filename[:-3]}')
                    print(f"✅ Berhasil memuat: {filename}")
                except Exception as e:
                    print(f"❌ Gagal memuat {filename}: {e}")

    async def on_ready(self):
        print(f"🤖 Bot Miu ({self.user}) udah online dan siap melayani!")
        print(f"📊 Total server: {len(self.guilds)}")
        print(f"👑 Owner ID: {self.owner_ids}")

# ==========================================
# 4. JALANKAN WEB SERVER & BOT
# ==========================================
def main():
    # Nyalakan mini web server dari keep_alive.py
    keep_alive()
    
    # Inisialisasi dan jalankan bot
    bot = MiuBot()
    bot.run(os.getenv("DISCORD_TOKEN"))

if __name__ == "__main__":
    main()