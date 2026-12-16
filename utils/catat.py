# utils/catat.py
# Mencatat berapa kali sebuah item pernah didapat pemain (dipakai oleh Miu cek).


def catat_dapat(data_user, daftar_item):
    """Tambah hitungan 'total didapat' untuk tiap item di daftar_item."""
    rekap = data_user.setdefault("total_didapat", {})
    for item in daftar_item:
        rekap[item] = rekap.get(item, 0) + 1
