"""Logika auto-battle murni (tanpa Discord), jadi gampang dites."""
import random

from utils.prajurit import ROLE_EMOJI, statistik

MAKS_RONDE = 30
SKILL_MAGE = 1.6  # Mage: tiap serangan ke-3, ATK dikali ini


def buat_unit(kode, level, sisi):
    p = statistik(kode, level)
    return {**p, "sisi": sisi, "max_hp": p["hp"], "aksi": 0}


def pilih_target(musuh):
    hidup = [u for u in musuh if u["hp"] > 0]
    tank = [u for u in hidup if u["role"] == "Tank"]  # Tank diincar dulu
    return random.choice(tank or hidup)


def serang(a, t):
    a["aksi"] += 1
    skill = a["role"] == "Mage" and a["aksi"] % 3 == 0
    atk = a["atk"] * (SKILL_MAGE if skill else 1)
    # Damage = ATK - DEF*0.5, minimal 10% ATK supaya battle tidak macet
    dmg = round(max(atk - t["defense"] * 0.5, atk * 0.1) * random.uniform(0.9, 1.1))
    t["hp"] = max(0, t["hp"] - dmg)
    tanda = ["🔵", "🔴"][a["sisi"]]
    log = f"{tanda} {ROLE_EMOJI[a['role']]} {a['nama']} {'✨ SKILL ' if skill else ''}→ {t['nama']} **-{dmg}**"
    return log + (" 💀" if t["hp"] == 0 else "")


def status(tim):
    baris = []
    for u in tim:
        isi = -(-u["hp"] * 8 // u["max_hp"])  # bar 8 kotak (dibulatkan ke atas)
        baris.append(f"{ROLE_EMOJI[u['role']]} {u['nama']} Lv.{u['level']}\n`{'█' * isi}{'░' * (8 - isi)}` {u['hp']}/{u['max_hp']}")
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
            if u["hp"] > 0 and any(m["hp"] > 0 for m in musuh):
                log.append(serang(u, pilih_target(musuh)))
        ronde.append({"nomor": nomor, "log": "\n".join(log), "status": [status(t) for t in tim]})
        for sisi in (0, 1):
            if all(u["hp"] == 0 for u in tim[sisi]):
                return 1 - sisi, ronde
    # Batas ronde habis: yang sisa HP (persen) lebih besar menang
    sisa = [sum(u["hp"] for u in t) / sum(u["max_hp"] for u in t) for t in tim]
    return (None if sisa[0] == sisa[1] else int(sisa[1] > sisa[0])), ronde
