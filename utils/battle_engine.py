"""Logika auto-battle murni (tanpa Discord), jadi gampang dites."""
import random

from utils.prajurit import ROLE_EMOJI, statistik

MAKS_RONDE = 30
JURUS_SETIAP = 3  # jurus keluar di giliran ke-3, 6, 9, dst
BAKAR = 0.25      # damage bakar per giliran = ATK x angka ini


def buat_unit(kode, level, sisi):
    p = statistik(kode, level)
    return {**p, "sisi": sisi, "max_hp": p["hp"], "aksi": 0, "tameng": 0, "bakar": 0, "api": 0}


def pilih_target(musuh):
    hidup = [u for u in musuh if u["hp"] > 0]
    tank = [u for u in hidup if u["role"] == "Tank"]  # Tank diincar dulu
    return random.choice(tank or hidup)


def lukai(t, dmg):
    """Kurangi HP target. Return (teks damage, tanda KO)."""
    if t["tameng"] > 0:
        t["tameng"] -= 1
        dmg *= 0.5
    dmg = max(1, round(dmg))
    t["hp"] = max(0, t["hp"] - dmg)
    return f"**-{dmg}**" + (" 💀" if t["hp"] == 0 else "")


def pukul(a, t, kali=1.0, tembus=False):
    atk = a["atk"] * kali
    # Damage = ATK - DEF*0.5, minimal 10% ATK supaya battle tidak macet
    pertahanan = 0 if tembus else t["defense"] * 0.5
    return f"{t['nama']} " + lukai(t, max(atk - pertahanan, atk * 0.1) * random.uniform(0.9, 1.1))


def bakar(a, t):
    if t["hp"] > 0:
        t["bakar"], t["api"] = 2, a["atk"] * BAKAR


def serang(a, kawan, musuh):
    a["aksi"] += 1
    tanda = ["🔵", "🔴"][a["sisi"]]
    if a["aksi"] % JURUS_SETIAP:
        return f"{tanda} {a['emoji']} {a['nama']} → {pukul(a, pilih_target(musuh))}"

    kode = a["kode"]
    hidup = [u for u in musuh if u["hp"] > 0]
    awalan = f"{tanda} {a['emoji']} {a['nama']} ✨ SKILL **{a['jurus']}** → "

    if kode in ("gajah", "titan", "ratu"):  # kena semua musuh
        kali = {"gajah": 1.15, "titan": 0.75, "ratu": 1.05}[kode]
        hasil = []
        for t in hidup:
            hasil.append(pukul(a, t, kali))
            if kode == "titan":
                bakar(a, t)
        return awalan + ", ".join(hasil)

    t = pilih_target(musuh)
    if kode == "raka":
        return awalan + pukul(a, t, 1.7)
    if kode == "jaka":
        return awalan + pukul(a, t, 1.3, tembus=True)
    if kode == "wira":
        pertama = pukul(a, t, 1.1)
        if any(u["hp"] > 0 for u in musuh):
            return awalan + pertama + ", " + pukul(a, pilih_target(musuh), 1.1)
        return awalan + pertama
    if kode == "garuda":
        return awalan + pukul(a, min(hidup, key=lambda u: u["hp"]), 1.6)
    if kode == "kirana":
        hasil = [pukul(a, t, 1.35)]
        lain = [u for u in hidup if u is not t]
        if lain:
            hasil.append(pukul(a, random.choice(lain), 0.5))
        return awalan + ", ".join(hasil)
    if kode == "sari":
        hasil = pukul(a, t)
        bakar(a, t)
        return awalan + hasil + " 🔥"
    if kode == "bima":
        a["tameng"] = 2
        return awalan + pukul(a, t) + " 🛡️"
    if kode == "benteng":
        for u in kawan:
            if u["hp"] > 0:
                u["tameng"] = max(u["tameng"], 2 if u is a else 1)
        return awalan + pukul(a, t) + " (tim terlindungi)"
    if kode == "nila":
        hasil = pukul(a, t)
        teman = min((u for u in kawan if u["hp"] > 0), key=lambda u: u["hp"] / u["max_hp"])
        pulih = min(round(a["atk"] * 0.25), teman["max_hp"] - teman["hp"])
        teman["hp"] += pulih
        return awalan + hasil + f", {teman['nama']} +{pulih} HP"
    return awalan + pukul(a, t, 1.5)  # prajurit baru tanpa jurus khusus


def status(tim):
    baris = []
    for u in tim:
        isi = -(-u["hp"] * 8 // u["max_hp"])  # bar 8 kotak (dibulatkan ke atas)
        baris.append(f"{u["emoji"]} {u["nama"]} Lv.{u['level']}\n`{'█' * isi}{'░' * (8 - isi)}` {u['hp']}/{u['max_hp']}")
    return "\n".join(baris)


def simulasi(tim_a, tim_b):
    """Return (pemenang: 0/1/None, daftar ronde)."""
    # tim_a / tim_b = daftar (kode, level)
    tim = [[buat_unit(k, lv, s) for k, lv in t] for s, t in enumerate((tim_a, tim_b))]
    ronde = []
    for nomor in range(1, MAKS_RONDE + 1):
        log = []
        # Urutan giliran: SPD tertinggi dulu, seri diacak
        urutan = sorted(tim[0] + tim[1], key=lambda u: (u["spd"], random.random()), reverse=True)
        for u in urutan:
            musuh = tim[1 - u["sisi"]]
            if u["hp"] > 0 and u["bakar"] > 0 and any(m["hp"] > 0 for m in musuh):
                u["bakar"] -= 1
                log.append(f"🔥 {u['nama']} terbakar " + lukai(u, u["api"]))
            if u["hp"] > 0 and any(m["hp"] > 0 for m in musuh):
                log.append(serang(u, tim[u["sisi"]], musuh))
        ronde.append({"nomor": nomor, "log": "\n".join(log), "status": [status(t) for t in tim]})
        for sisi in (0, 1):
            if all(u["hp"] == 0 for u in tim[sisi]):
                return 1 - sisi, ronde
    # Batas ronde habis: yang sisa HP (persen) lebih besar menang
    sisa = [sum(u["hp"] for u in t) / sum(u["max_hp"] for u in t) for t in tim]
    return (None if sisa[0] == sisa[1] else int(sisa[1] > sisa[0])), ronde
