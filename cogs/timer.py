import discord
import asyncio
import re
from discord.ext import commands

class Timer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.alarm_tasks = {}

    async def jalankan_alarm(self, channel, target, durasi_detik, angka_waktu, satuan_waktu):
        try:
            await channel.send(f"Sip! Miu set timer buat {target.mention} selama {angka_waktu} {satuan_waktu}. Siap-siap aku teror nanti! 🕒😈")
            await asyncio.sleep(durasi_detik)

            for siklus in range(3):
                for _ in range(5):
                    await channel.send(f"🔔 {target.mention} WOY! WAKTUNYA HABIS! BANGUUUN!")
                    await asyncio.sleep(1.5)
                if siklus < 2: await asyncio.sleep(60)

            await channel.send(f"✅ Hadeh, {target.mention} kebal ya? Yaudah deh Miu capek, timernya otomatis Miu matiin!")
            if target.id in self.alarm_tasks: del self.alarm_tasks[target.id]
        except asyncio.CancelledError:
            pass

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author == self.bot.user: return
        isi_pesan = message.content.lower()

        # 1. MATIKAN ALARM
        if "iya miu" in isi_pesan or "ga jadi miu" in isi_pesan:
            task_to_cancel, target_id_to_del = None, None
            
            for t_id, data in self.alarm_tasks.items():
                is_target = (message.author.id == t_id) or (message.guild and message.guild.get_role(t_id) in message.author.roles)
                is_creator = (message.author.id == data["creator_id"])

                if "iya miu" in isi_pesan and (is_target or is_creator):
                    task_to_cancel, target_id_to_del = data["task"], t_id; break
                elif "ga jadi miu" in isi_pesan and is_creator:
                    task_to_cancel, target_id_to_del = data["task"], t_id; break

            if task_to_cancel:
                task_to_cancel.cancel()
                del self.alarm_tasks[target_id_to_del]
                await message.reply("Nah, gitu dong nyahut! 😌 Alarm udah Miu matiin ya." if "iya miu" in isi_pesan else "Yee labil! Yaudah timer-nya Miu batalin. 🙄")
                return

        # 2. BUAT ALARM DARI CHAT
        timer_match = re.search(r"timer.*?(\d+)\s*(detik|menit|jam)", isi_pesan)
        if timer_match:
            angka, satuan = int(timer_match.group(1)), timer_match.group(2)
            target = message.author

            if message.mentions:
                target = message.mentions[0]
                if not message.author.guild_permissions.administrator: return await message.reply("Eits, cuma Admin yang boleh nerror orang! 😝")
            elif message.role_mentions:
                target = message.role_mentions[0]
                if not message.author.guild_permissions.administrator: return await message.reply("Eits, cuma Admin yang boleh nerror role! 😝")

            durasi = angka if satuan == "detik" else (angka * 60 if satuan == "menit" else angka * 3600)

            if target.id in self.alarm_tasks:
                return await message.reply("Timer masih jalan! Matiin dulu (ketik `ga jadi Miu`). 🙄")

            task = asyncio.create_task(self.jalankan_alarm(message.channel, target, durasi, angka, satuan))
            self.alarm_tasks[target.id] = {"task": task, "creator_id": message.author.id}

async def setup(bot):
    await bot.add_cog(Timer(bot))
    