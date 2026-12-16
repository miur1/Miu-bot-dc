from datetime import datetime, timedelta, timezone

def dapatkan_waktu_wib():
    return datetime.now(timezone(timedelta(hours=7)))

def sisa_waktu_ke_tengah_malam():
    sekarang = dapatkan_waktu_wib()
    besok = sekarang + timedelta(days=1)
    tengah_malam = datetime(besok.year, besok.month, besok.day, 0, 0, 0, tzinfo=timezone(timedelta(hours=7)))
    return (tengah_malam - sekarang).total_seconds()
    