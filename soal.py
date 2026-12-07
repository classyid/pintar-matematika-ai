"""Pembangkit soal matematika SD kelas 4.

Setiap pembangkit menerima objek ``random.Random`` dan mengembalikan dict:
    {"teks": str, "pilihan": [str × 4], "benar": indeks, "pembahasan": str}
ditambah "gambar" (SVG) bila soalnya bergambar. Soal Bahasa Inggris (soal_inggris.py)
juga dapat membawa "bacaan".
"""

import random
from math import cos, gcd, hypot, radians, sin

JUMLAH_SOAL = 20

# Subtopik pengukuran; siswa boleh memilih beberapa sekaligus.
SUBTOPIK_UKUR = [
    {"kode": "panjang", "nama": "Panjang"},
    {"kode": "berat", "nama": "Berat"},
    {"kode": "volume", "nama": "Volume"},
    {"kode": "waktu", "nama": "Waktu"},
    {"kode": "kuantitas", "nama": "Kuantitas (lusin, kodi, rim)"},
]

TOPIK = [
    {"kode": "tambah-kurang", "nama": "Penjumlahan & Pengurangan", "ikon": "➕",
     "ket": "Bilangan ribuan sampai puluh ribuan"},
    {"kode": "perkalian", "nama": "Perkalian", "ikon": "✖️",
     "ket": "Perkalian bersusun dan kali 10, 100, 1.000"},
    {"kode": "pembagian", "nama": "Pembagian", "ikon": "➗",
     "ket": "Pembagian habis dan bersisa"},
    {"kode": "pecahan", "nama": "Pecahan", "ikon": "🍕",
     "ket": "Senilai, menyederhanakan, tambah, kurang, desimal"},
    {"kode": "kpk-fpb", "nama": "Faktor, Kelipatan, KPK & FPB", "ikon": "🔢",
     "ket": "Faktor, kelipatan, bilangan prima, KPK, FPB"},
    {"kode": "pembulatan", "nama": "Nilai Tempat & Pembulatan", "ikon": "🎯",
     "ket": "Nilai tempat, pembulatan, penaksiran"},
    {"kode": "keliling-luas", "nama": "Keliling & Luas", "ikon": "📐",
     "ket": "Persegi, persegi panjang, segitiga"},
    {"kode": "bangun-datar", "nama": "Bangun Datar", "ikon": "🔷",
     "ket": "Kurva, segi banyak, segitiga & segiempat, komposisi"},
    {"kode": "pengukuran", "nama": "Pengukuran", "ikon": "📏",
     "ket": "Panjang, berat, volume, waktu (bisa pilih beberapa)", "subtopik": SUBTOPIK_UKUR},
    {"kode": "soal-cerita", "nama": "Soal Cerita", "ikon": "📖",
     "ket": "Soal cerita sehari-hari"},
    {"kode": "campuran", "nama": "Campuran Semua Topik", "ikon": "🌈",
     "ket": "Gabungan semua topik"},
    {"kode": "asesmen", "nama": "Latihan Asesmen", "ikon": "📝",
     "ket": "Sesuai kisi-kisi: pecahan, bangun datar, pengukuran panjang & berat"},
]


# ---------------------------------------------------------------- alat bantu

def fmt(n):
    """Tulis bilangan bulat gaya Indonesia: 12500 -> '12.500'."""
    return f"{n:,}".replace(",", ".")


def kpk(a, b):
    return a * b // gcd(a, b)


def _selisih(jawab):
    if jawab < 20:
        return [1, 2, 3, 4]
    if jawab < 200:
        return [1, 2, 5, 10, 20]
    if jawab < 2000:
        return [1, 10, 20, 100, 200]
    return [10, 100, 200, 1000, 2000]


def angka(r, teks, jawab, pembahasan, salah=(), satuan="", awalan="", langkah=None):
    """Soal berjawaban bilangan bulat. ``salah`` = pengecoh dari kesalahan umum."""
    kandidat = [s for s in dict.fromkeys(salah) if s != jawab and s >= 0]
    r.shuffle(kandidat)
    kandidat = kandidat[:3]
    langkah = langkah or _selisih(jawab)
    k = 1
    while len(kandidat) < 3:
        for _ in range(40):
            v = jawab + r.choice([-1, 1]) * r.choice(langkah) * k
            if v >= 0 and v != jawab and v not in kandidat:
                kandidat.append(v)
                break
        else:
            k += 1
    tulis = lambda v: f"{awalan}{fmt(v)}{satuan}"
    return teks_pilihan(r, teks, tulis(jawab), [tulis(v) for v in kandidat], pembahasan)


def teks_pilihan(r, teks, jawab, salah, pembahasan):
    """Soal dengan pilihan berupa teks. Butuh minimal 3 pengecoh berbeda."""
    jawab = str(jawab)
    kandidat = [s for s in dict.fromkeys(map(str, salah)) if s != jawab]
    if len(kandidat) < 3:
        raise ValueError(f"pengecoh kurang untuk soal: {teks}")
    r.shuffle(kandidat)
    pilihan = kandidat[:3] + [jawab]
    r.shuffle(pilihan)
    return {"teks": teks, "pilihan": pilihan, "benar": pilihan.index(jawab),
            "pembahasan": pembahasan}


# ------------------------------------------------- penjumlahan & pengurangan

def tk_tambah(r):
    a, b = r.randint(1000, 9999), r.randint(100, 9999)
    return angka(r, f"{fmt(a)} + {fmt(b)} = …", a + b,
                 f"{fmt(a)} + {fmt(b)} = {fmt(a + b)}")


def tk_tambah_besar(r):
    a, b = r.randint(10000, 60000), r.randint(1000, 39999)
    return angka(r, f"{fmt(a)} + {fmt(b)} = …", a + b,
                 f"{fmt(a)} + {fmt(b)} = {fmt(a + b)}")


def tk_kurang(r):
    a = r.randint(2000, 99999)
    b = r.randint(100, a - 1)
    return angka(r, f"{fmt(a)} − {fmt(b)} = …", a - b,
                 f"{fmt(a)} − {fmt(b)} = {fmt(a - b)}")


def tk_hilang_tambah(r):
    a, b = r.randint(500, 9000), r.randint(500, 9000)
    return angka(r, f"… + {fmt(b)} = {fmt(a + b)}", a,
                 f"Bilangan yang hilang = {fmt(a + b)} − {fmt(b)} = {fmt(a)}",
                 salah=[a + 2 * b])


def tk_hilang_kurang(r):
    a = r.randint(2000, 9999)
    b = r.randint(500, a - 100)
    return angka(r, f"{fmt(a)} − … = {fmt(a - b)}", b,
                 f"Bilangan yang hilang = {fmt(a)} − {fmt(a - b)} = {fmt(b)}",
                 salah=[a + (a - b)])


def tk_campur(r):
    a, b = r.randint(1000, 9000), r.randint(500, 5000)
    c = r.randint(200, a + b - 100)
    return angka(r, f"{fmt(a)} + {fmt(b)} − {fmt(c)} = …", a + b - c,
                 f"{fmt(a)} + {fmt(b)} = {fmt(a + b)}, lalu {fmt(a + b)} − {fmt(c)} = {fmt(a + b - c)}",
                 salah=[a + b + c])


# ------------------------------------------------------------------ perkalian

def kali_1(r):
    a, b = r.randint(12, 99), r.randint(2, 9)
    return angka(r, f"{a} × {b} = …", a * b, f"{a} × {b} = {a * b}",
                 salah=[(a + 1) * b, a * (b + 1), (a - 1) * b])


def kali_2(r):
    a, b = r.randint(11, 49), r.randint(11, 29)
    return angka(r, f"{a} × {b} = …", a * b,
                 f"{a} × {b} = ({a} × {b // 10 * 10}) + ({a} × {b % 10}) = "
                 f"{a * (b // 10 * 10)} + {a * (b % 10)} = {fmt(a * b)}",
                 salah=[(a + 1) * b, a * (b + 1), a * b + 10, a * b - 10])


def kali_3(r):
    a, b = r.randint(101, 999), r.randint(2, 9)
    return angka(r, f"{a} × {b} = …", a * b, f"{a} × {b} = {fmt(a * b)}",
                 salah=[(a + 10) * b, a * (b + 1), (a - 10) * b, a * b + 100])


def kali_10(r):
    a, p = r.randint(2, 999), r.choice([10, 100, 1000])
    nol = len(str(p)) - 1
    return angka(r, f"{fmt(a)} × {fmt(p)} = …", a * p,
                 f"Dikali {fmt(p)} berarti menambahkan {nol} angka nol: {fmt(a * p)}",
                 salah=[a * p * 10, a * p // 10, a * p + p, a * p * 100])


def kali_hilang(r):
    a, b = r.randint(3, 25), r.randint(3, 12)
    return angka(r, f"… × {b} = {a * b}", a,
                 f"Bilangan yang hilang = {a * b} : {b} = {a}")


def kali_tiga(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9)
    return angka(r, f"{a} × {b} × {c} = …", a * b * c,
                 f"{a} × {b} = {a * b}, lalu {a * b} × {c} = {a * b * c}",
                 salah=[a * b + c, a + b * c, a * b * (c + 1)])


# ------------------------------------------------------------------ pembagian

def bagi_1(r):
    b, q = r.randint(2, 9), r.randint(12, 150)
    return angka(r, f"{fmt(b * q)} : {b} = …", q,
                 f"{fmt(b * q)} : {b} = {q}, karena {q} × {b} = {fmt(b * q)}")


def bagi_2(r):
    b, q = r.randint(11, 25), r.randint(4, 30)
    return angka(r, f"{fmt(b * q)} : {b} = …", q,
                 f"{fmt(b * q)} : {b} = {q}, karena {q} × {b} = {fmt(b * q)}")


def bagi_sisa(r):
    b = r.randint(3, 9)
    q, s = r.randint(5, 40), r.randint(1, b - 1)
    n = b * q + s
    return angka(r, f"Sisa pembagian {n} : {b} adalah …", s,
                 f"{n} : {b} = {q} sisa {s}, karena {q} × {b} = {b * q} dan {n} − {b * q} = {s}",
                 langkah=[1, 2, 3])


def bagi_hilang(r):
    b, q = r.randint(3, 12), r.randint(6, 40)
    return angka(r, f"… : {b} = {q}", b * q,
                 f"Bilangan yang hilang = {q} × {b} = {fmt(b * q)}",
                 salah=[b * q + b, b * q - b, q + b])


def bagi_10(r):
    q, p = r.randint(3, 99), r.choice([10, 100])
    return angka(r, f"{fmt(q * p)} : {p} = …", q,
                 f"Dibagi {p} berarti menghilangkan {len(str(p)) - 1} angka nol: {q}",
                 salah=[q * 10, q * 100, q * p])


def bagi_campur(r):
    b, q, c = r.randint(2, 9), r.randint(5, 30), r.randint(2, 6)
    return angka(r, f"{b * q} : {b} × {c} = …", q * c,
                 f"Kerjakan dari kiri: {b * q} : {b} = {q}, lalu {q} × {c} = {q * c}")


# -------------------------------------------------------------------- pecahan

def _pecahan_sederhana(r, maks=9):
    while True:
        b = r.randint(2, maks)
        a = r.randint(1, b - 1)
        if gcd(a, b) == 1:
            return a, b


def pc_senilai(r):
    a, b = _pecahan_sederhana(r)
    k = r.randint(2, 6)
    return angka(r, f"{a}/{b} = …/{b * k}   Bilangan yang tepat untuk mengisi titik-titik adalah …",
                 a * k,
                 f"Penyebut dikali {k} ({b} × {k} = {b * k}), maka pembilang juga dikali {k}: {a} × {k} = {a * k}",
                 salah=[a + k, a + b * k - b, a * k + 1])


def pc_sederhana(r):
    a, b = _pecahan_sederhana(r)
    k = r.randint(2, 6)
    return teks_pilihan(
        r, f"Bentuk paling sederhana dari {a * k}/{b * k} adalah …", f"{a}/{b}",
        [f"{a + 1}/{b}", f"{a}/{b + 1}", f"{a * k}/{b}", f"{a + 1}/{b + 1}", f"{b}/{a}"],
        f"Pembilang dan penyebut sama-sama dibagi {k}: {a * k}/{b * k} = {a}/{b}")


def pc_tambah(r):
    b = r.randint(5, 15)
    a = r.randint(1, b - 3)
    c = r.randint(1, b - a - 1)
    s = a + c
    return teks_pilihan(
        r, f"{a}/{b} + {c}/{b} = …", f"{s}/{b}",
        [f"{s}/{2 * b}", f"{s + 1}/{b}", f"{s - 1}/{b}" if s > 1 else f"{s + 2}/{b}",
         f"{a * c + 1}/{b * b}", f"{s + 1}/{2 * b}"],
        f"Penyebut sama, jadi cukup jumlahkan pembilang: {a} + {c} = {s}, hasilnya {s}/{b}")


def pc_kurang(r):
    b = r.randint(5, 15)
    a = r.randint(3, b - 1)
    c = r.randint(1, a - 1)
    s = a - c
    return teks_pilihan(
        r, f"{a}/{b} − {c}/{b} = …", f"{s}/{b}",
        [f"{a + c}/{b}", f"{s + 1}/{b}", f"{s}/{2 * b}", f"{s + 2}/{b}", f"{a}/{b}"],
        f"Penyebut sama, jadi cukup kurangkan pembilang: {a} − {c} = {s}, hasilnya {s}/{b}")


def pc_banding(r):
    besar = r.random() < 0.5
    kata = "paling besar" if besar else "paling kecil"
    if r.random() < 0.5:
        b = r.randint(7, 15)
        pemb = r.sample(range(1, b), 4)
        pilih = max(pemb) if besar else min(pemb)
        opsi = [f"{p}/{b}" for p in pemb]
        jawab = f"{pilih}/{b}"
        bahas = (f"Penyebut sama, jadi bandingkan pembilangnya. "
                 f"Pembilang {kata} adalah {pilih}, jadi jawabannya {jawab}")
    else:
        a = r.randint(1, 3)
        peny = r.sample(range(a + 1, 13), 4)
        pilih = min(peny) if besar else max(peny)
        opsi = [f"{a}/{p}" for p in peny]
        jawab = f"{a}/{pilih}"
        bahas = (f"Pembilang sama. Semakin besar penyebut, semakin kecil pecahannya. "
                 f"Jadi yang {kata} adalah {jawab}")
    opsi.remove(jawab)
    return teks_pilihan(r, f"Pecahan yang {kata} di antara pilihan berikut adalah …",
                        jawab, opsi, bahas)


def pc_campuran(r):
    w, d = r.randint(1, 5), r.randint(2, 9)
    n = r.randint(1, d - 1)
    j = w * d + n
    return teks_pilihan(
        r, f"Pecahan campuran {w} {n}/{d} jika diubah menjadi pecahan biasa adalah …",
        f"{j}/{d}",
        [f"{w + n}/{d}", f"{w * n + d}/{d}", f"{j + 1}/{d}", f"{j}/{d + 1}", f"{j + d}/{d}"],
        f"({w} × {d}) + {n} = {j}, jadi {w} {n}/{d} = {j}/{d}")


_DESIMAL = {"1/2": "0,5", "1/4": "0,25", "3/4": "0,75", "1/5": "0,2", "2/5": "0,4",
            "3/5": "0,6", "4/5": "0,8", "1/10": "0,1", "2/10": "0,2", "3/10": "0,3",
            "4/10": "0,4", "6/10": "0,6", "7/10": "0,7", "8/10": "0,8", "9/10": "0,9"}

# (desimal, pecahan paling sederhana, pembilang per-10/100, penyebut 10/100)
_DESIMAL_SEDERHANA = [
    ("0,5", "1/2", 5, 10), ("0,25", "1/4", 25, 100), ("0,75", "3/4", 75, 100),
    ("0,2", "1/5", 2, 10), ("0,4", "2/5", 4, 10), ("0,6", "3/5", 6, 10), ("0,8", "4/5", 8, 10),
    ("0,1", "1/10", 1, 10), ("0,3", "3/10", 3, 10), ("0,7", "7/10", 7, 10), ("0,9", "9/10", 9, 10),
    ("0,05", "1/20", 5, 100), ("0,15", "3/20", 15, 100), ("0,35", "7/20", 35, 100),
    ("0,45", "9/20", 45, 100), ("0,55", "11/20", 55, 100), ("0,65", "13/20", 65, 100),
    ("0,85", "17/20", 85, 100), ("0,95", "19/20", 95, 100),
    ("0,12", "3/25", 12, 100), ("0,24", "6/25", 24, 100), ("0,36", "9/25", 36, 100),
    ("0,48", "12/25", 48, 100), ("0,64", "16/25", 64, 100),
]


def pc_desimal(r):
    p, d = r.choice(list(_DESIMAL.items()))
    lain = [v for v in dict.fromkeys(_DESIMAL.values()) if v != d]
    a, b = p.split("/")
    palsu = f"{a},{b}"
    if palsu != d:
        lain = r.sample(lain, 3) + [palsu]
    return teks_pilihan(r, f"Bentuk desimal dari {p} adalah …", d, lain,
                        f"{p} = {a} : {b} = {d}")


def pc_desimal_ke_pecahan(r):
    des, pec, num, den = r.choice(_DESIMAL_SEDERHANA)
    lain = [p for _, p, _, _ in _DESIMAL_SEDERHANA if p != pec]
    faktor = gcd(num, den)
    bahas = (f"{des} = {num}/{den}. Disederhanakan (dibagi {faktor}) menjadi {pec}"
             if faktor > 1 else f"{des} memiliki satu angka di belakang koma, jadi pecahannya {pec}")
    return teks_pilihan(r, f"Bentuk pecahan biasa yang paling sederhana dari {des} adalah …",
                        pec, lain, bahas)


def pc_persen(r):
    des, pec, num, den = r.choice(_DESIMAL_SEDERHANA)
    persen = num * (100 // den)
    a, b = map(int, pec.split("/"))
    k = 100 // b
    faktor = gcd(persen, 100)
    mode = r.randrange(4)
    if mode == 0:
        dekat = [persen + s for s in (-20, -15, -10, -5, 5, 10, 15, 20)
                 if 0 < persen + s < 100]
        if 100 - persen != persen:
            dekat.append(100 - persen)
        lain = [f"{x}%" for x in dict.fromkeys(dekat)]
        return teks_pilihan(
            r, f"Pecahan {pec} jika diubah ke dalam bentuk persen menjadi …", f"{persen}%", lain,
            f"{pec} = ({a} × {k})/({b} × {k}) = {persen}/100 = {persen}%")
    if mode == 1:
        lain = [p for _, p, _, _ in _DESIMAL_SEDERHANA if p != pec]
        bahas = (f"{persen}% = {persen}/100. Disederhanakan (dibagi {faktor}) menjadi {pec}"
                 if faktor > 1 else f"{persen}% = {persen}/100 = {pec}")
        return teks_pilihan(
            r, f"Bentuk pecahan biasa paling sederhana dari {persen}% adalah …", pec, lain, bahas)
    if mode == 2:
        lain = [d for d, _, _, _ in _DESIMAL_SEDERHANA if d != des]
        return teks_pilihan(
            r, f"Bentuk desimal dari {persen}% adalah …", des, lain,
            f"{persen}% = {persen}/100 = {des}")
    lain_baris = [(d, p) for d, p, _, _ in _DESIMAL_SEDERHANA if p != pec]
    r.shuffle(lain_baris)
    salah = [f"{pec} dan {lain_baris[0][0]}", f"{lain_baris[1][1]} dan {des}",
             f"{lain_baris[2][1]} dan {lain_baris[2][0]}", f"{lain_baris[3][1]} dan {lain_baris[3][0]}"]
    bahas = (f"{persen}% = {persen}/100. Disederhanakan (dibagi {faktor}) menjadi {pec}, "
             f"dan bentuk desimalnya {des}")
    return teks_pilihan(
        r, f"Bentuk pecahan biasa paling sederhana dan bentuk desimal dari {persen}% berturut-turut adalah …",
        f"{pec} dan {des}", salah, bahas)


def pc_urut(r):
    naik = r.random() < 0.5
    arah = "terkecil hingga terbesar" if naik else "terbesar hingga terkecil"
    if r.random() < 0.5:
        a = r.choice([1, 1, 1, 2, 3])
        calon_p = [p for p in range(a + 1, 15) if gcd(a, p) == 1]
        peny = r.sample(calon_p, 4)
        target = sorted(peny, reverse=naik)
        tampil = list(peny)
        while tampil == target:
            r.shuffle(tampil)
        tulis = lambda ps: ", ".join(f"{a}/{p}" for p in ps)
        w, x, y, z = target
        salah = [tulis(u) for u in ([z, y, x, w], [x, w, y, z], [w, y, x, z], [w, x, z, y], [z, x, y, w])]
        return teks_pilihan(
            r, f"Perhatikan pecahan berikut: {tulis(tampil)}. Urutan pecahan dari yang {arah} adalah …",
            tulis(target), salah,
            f"Untuk pecahan berpembilang sama ({a}), semakin besar penyebutnya maka nilainya semakin kecil. "
            f"Urutan dari yang {arah}: {tulis(target)}")
    b = r.randint(6, 15)
    pemb = r.sample(range(1, b), 4)
    target = sorted(pemb, reverse=not naik)
    tampil = list(pemb)
    while tampil == target:
        r.shuffle(tampil)
    tulis = lambda ps: ", ".join(f"{p}/{b}" for p in ps)
    w, x, y, z = target
    salah = [tulis(u) for u in ([z, y, x, w], [x, w, y, z], [w, y, x, z], [w, x, z, y], [z, x, y, w])]
    return teks_pilihan(
        r, f"Perhatikan pecahan berikut: {tulis(tampil)}. Urutan pecahan dari yang {arah} adalah …",
        tulis(target), salah,
        f"Penyebut sudah sama ({b}), cukup urutkan pembilangnya dari yang {arah}: {tulis(target)}")


def pc_tanda(r):
    jenis = r.randrange(3)
    if jenis == 0:
        b = r.randint(4, 15)
        a, c = r.sample(range(1, b), 2)
        p1, p2 = f"{a}/{b}", f"{c}/{b}"
        tanda = "<" if a < c else ">"
        bahas = f"Penyebut sudah sama ({b}), bandingkan pembilangnya: {a} {tanda} {c}, jadi {p1} {tanda} {p2}"
    elif jenis == 1:
        a = r.randint(1, 4)
        b, d = r.sample(range(a + 1, 13), 2)
        p1, p2 = f"{a}/{b}", f"{a}/{d}"
        tanda = ">" if b < d else "<"
        arah_p = "<" if b < d else ">"
        bahas = (f"Pembilang sama ({a}). Semakin besar penyebut, nilainya semakin kecil. "
                 f"Karena {b} {arah_p} {d}, maka {p1} {tanda} {p2}")
    else:
        a, b = _pecahan_sederhana(r, 8)
        k = r.randint(2, 5)
        pasangan = [(a, b), (a * k, b * k)]
        r.shuffle(pasangan)
        (a1, b1), (a2, b2) = pasangan
        p1, p2, tanda = f"{a1}/{b1}", f"{a2}/{b2}", "="
        bahas = f"{a}/{b} pembilang dan penyebut dikali {k} menjadi {a * k}/{b * k}, jadi {p1} = {p2}"
    salah = {"<": [">", "=", "≥"], ">": ["<", "=", "≤"], "=": ["<", ">", "≠"]}[tanda]
    return teks_pilihan(
        r, f"Tanda perbandingan yang tepat untuk mengisi titik-titik pada {p1} … {p2} adalah …",
        tanda, salah, bahas)


def pc_senilai_pilih(r):
    a, b = _pecahan_sederhana(r, 8)
    k = r.randint(2, 5)
    jawab = f"{a * k}/{b * k}"
    calon = [
        (a * k - 1, b * k), (a * k + 1, b * k), (a * k + 2, b * k), (a * k + 3, b * k),
        (a * k, b * k + 1), (a + k, b + k), (a * (k - 1) if k > 2 else a * (k + 1), b * k),
    ]
    salah = [f"{x}/{y}" for x, y in calon if x > 0 and y > 0 and x * b != y * a]
    return teks_pilihan(
        r, f"Pecahan yang senilai dengan {a}/{b} adalah …", jawab, salah,
        f"Pembilang dan penyebut {a}/{b} sama-sama dikali {k}: ({a} × {k})/({b} × {k}) = {jawab}")


def pc_dari(r):
    a, b = _pecahan_sederhana(r, 6)
    m = r.randint(2, 12)
    n = b * m
    return angka(r, f"{a}/{b} dari {n} adalah …", a * m,
                 f"{n} : {b} = {m}, lalu {m} × {a} = {a * m}",
                 salah=[m, n - a * m, a * n])


# ------------------------------------------------------------------ KPK & FPB

_PRIMA = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59]
_KOMPOSIT = [n for n in range(4, 61) if n not in _PRIMA]


def _faktor_prima(n):
    hasil, p = [], 2
    while n > 1:
        while n % p == 0:
            hasil.append(p)
            n //= p
        p += 1
    return hasil


def kf_kpk(r):
    while True:
        a, b = r.sample(range(2, 16), 2)
        if kpk(a, b) != max(a, b) or r.random() < 0.3:
            break
    k = kpk(a, b)
    return angka(r, f"KPK dari {a} dan {b} adalah …", k,
                 f"Kelipatan {a}: {', '.join(str(a * i) for i in range(1, k // a + 1)[-4:])}… "
                 f"Kelipatan {b}: {', '.join(str(b * i) for i in range(1, k // b + 1)[-4:])}… "
                 f"Kelipatan persekutuan terkecilnya {k}",
                 salah=[a * b, gcd(a, b), a + b, k * 2])


def kf_fpb(r):
    g = r.randint(2, 12)
    while True:
        m, n = r.sample(range(1, 8), 2)
        if gcd(m, n) == 1:
            break
    a, b = g * m, g * n
    return angka(r, f"FPB dari {a} dan {b} adalah …", g,
                 f"{a} = {g} × {m} dan {b} = {g} × {n}. Faktor persekutuan terbesarnya {g}",
                 salah=[kpk(a, b), g * 2, 1 if g > 2 else 3, abs(a - b) or g + 1])


def kf_faktor(r):
    n = r.choice([x for x in _KOMPOSIT if x >= 12])
    faktor = [f for f in range(2, n) if n % f == 0]
    bukan = [f for f in range(3, n) if n % f != 0]
    j = r.choice(faktor)
    return teks_pilihan(r, f"Bilangan berikut yang merupakan faktor dari {n} adalah …",
                        j, r.sample(bukan, 3),
                        f"{n} : {j} = {n // j} (habis dibagi), jadi {j} adalah faktor dari {n}")


def kf_kelipatan(r):
    n = r.randint(3, 9)
    j = n * r.randint(4, 12)
    bukan = [x for x in range(j - 15, j + 16) if x > n and x % n != 0]
    return teks_pilihan(r, f"Bilangan berikut yang merupakan kelipatan {n} adalah …",
                        j, r.sample(bukan, 3),
                        f"{j} = {n} × {j // n}, jadi {j} adalah kelipatan {n}")


def kf_prima(r):
    j = r.choice(_PRIMA[2:])
    bukan = r.sample([9, 15, 21, 25, 27, 33, 35, 39, 45, 49, 51, 57, 1], 2) + \
        [r.choice([x for x in _KOMPOSIT if x % 2 == 0])]
    return teks_pilihan(r, "Bilangan berikut yang merupakan bilangan prima adalah …",
                        j, bukan,
                        f"{j} hanya habis dibagi 1 dan {j}, jadi {j} bilangan prima")


def kf_faktorisasi(r):
    daftar = [12, 18, 20, 24, 28, 30, 36, 40, 42, 45, 48, 50, 54, 56, 60, 63, 70, 72, 75, 80, 84, 90]
    n = r.choice(daftar)
    tulis = lambda x: " × ".join(map(str, _faktor_prima(x)))
    lain = [tulis(x) for x in r.sample([d for d in daftar if d != n], 3)]
    return teks_pilihan(r, f"Faktorisasi prima dari {n} adalah …", tulis(n), lain,
                        f"{n} = {tulis(n)}")


def kf_banyak_faktor(r):
    n = r.choice([x for x in _KOMPOSIT if x >= 8])
    faktor = [f for f in range(1, n + 1) if n % f == 0]
    return angka(r, f"Banyak faktor dari {n} adalah …", len(faktor),
                 f"Faktor dari {n}: {', '.join(map(str, faktor))}. Banyaknya ada {len(faktor)}",
                 langkah=[1, 2, 3])


# -------------------------------------------------- nilai tempat & pembulatan

_TEMPAT = ["satuan", "puluhan", "ratusan", "ribuan", "puluh ribuan"]


def _digit_beda(r, banyak=5):
    d = r.sample(range(1, 10), banyak)
    return int("".join(map(str, d))), d


def nt_bulat(r):
    p, nama = r.choice([(10, "puluhan"), (100, "ratusan"), (1000, "ribuan")])
    while True:
        n = r.randint(p * 2, 99999 if p == 1000 else 9999)
        if n % p not in (0, p // 2):
            break
    bawah = n // p * p
    j = bawah + p if n % p >= p // 2 else bawah
    arah = "ke atas" if j > bawah else "ke bawah"
    lain = [bawah, bawah + p, n // (p * 10) * p * 10, n // (p * 10) * p * 10 + p * 10,
            j + p, j - p]
    if p > 10:
        lain.append(round(n / (p // 10)) * (p // 10))
    return angka(r, f"{fmt(n)} dibulatkan ke {nama} terdekat menjadi …", j,
                 f"Lihat angka di sebelah kanan {nama}. {fmt(n)} lebih dekat ke {fmt(j)}, jadi dibulatkan {arah}",
                 salah=lain)


def nt_nilai_angka(r):
    n, d = _digit_beda(r)
    i = r.randrange(5)
    nilai = d[i] * 10 ** (4 - i)
    return angka(r, f"Nilai angka {d[i]} pada bilangan {fmt(n)} adalah …", nilai,
                 f"Angka {d[i]} menempati tempat {_TEMPAT[4 - i]}, jadi nilainya {fmt(nilai)}",
                 salah=[d[i] * 10 ** k for k in range(5)])


def nt_tempat(r):
    n, d = _digit_beda(r)
    i = r.randrange(5)
    j = _TEMPAT[4 - i]
    return teks_pilihan(r, f"Angka {d[i]} pada bilangan {fmt(n)} menempati tempat …", j,
                        [t for t in _TEMPAT if t != j],
                        f"Dari kanan: satuan, puluhan, ratusan, ribuan, puluh ribuan. Angka {d[i]} ada di tempat {j}")


def nt_taksir(r):
    a, b = r.randint(110, 890), r.randint(110, 890)
    bulat = lambda x: (x + 50) // 100 * 100
    if a % 100 == 50 or b % 100 == 50:
        a, b = a + 7, b + 7
    j = bulat(a) + bulat(b)
    return angka(r, f"Taksiran hasil {a} + {b} dengan membulatkan ke ratusan terdekat adalah …", j,
                 f"{a} ≈ {bulat(a)} dan {b} ≈ {bulat(b)}, jadi {bulat(a)} + {bulat(b)} = {fmt(j)}",
                 salah=[j + 100, j - 100, j + 200, j - 200])


def nt_banding(r):
    besar = r.random() < 0.5
    kata = "terbesar" if besar else "terkecil"
    d = r.sample(range(1, 10), 4)
    semua = set()
    while len(semua) < 4:
        r.shuffle(d)
        semua.add(int("".join(map(str, d))))
    j = max(semua) if besar else min(semua)
    return teks_pilihan(r, f"Bilangan yang {kata} di antara pilihan berikut adalah …",
                        fmt(j), [fmt(x) for x in semua if x != j],
                        f"Bandingkan mulai dari angka ribuan, lalu ratusan, puluhan, satuan. Yang {kata} adalah {fmt(j)}")


def nt_panjang(r):
    n, d = _digit_beda(r)
    bagian = " + ".join(fmt(x * 10 ** (4 - i)) for i, x in enumerate(d))
    salah = [int("".join(map(str, p))) for p in
             (d[:1] + d[2:3] + d[1:2] + d[3:], d[:3] + d[4:] + d[3:4], d[1:2] + d[:1] + d[2:])]
    return angka(r, f"{bagian} = …", n,
                 f"Gabungkan sesuai nilai tempatnya: {fmt(n)}", salah=salah)


# ------------------------------------------------------------ keliling & luas

def kl_keliling_persegi(r):
    s = r.randint(5, 60)
    return angka(r, f"Sebuah persegi memiliki panjang sisi {s} cm. Kelilingnya adalah …", 4 * s,
                 f"Keliling persegi = 4 × sisi = 4 × {s} = {4 * s} cm",
                 salah=[s * s, 2 * s, 3 * s], satuan=" cm")


def kl_luas_persegi(r):
    s = r.randint(3, 25)
    return angka(r, f"Sebuah persegi memiliki panjang sisi {s} cm. Luasnya adalah …", s * s,
                 f"Luas persegi = sisi × sisi = {s} × {s} = {s * s} cm²",
                 salah=[4 * s, 2 * s, s * s + s], satuan=" cm²")


def _pp(r):
    l = r.randint(3, 20)
    return l + r.randint(2, 15), l


def kl_keliling_pp(r):
    p, l = _pp(r)
    return angka(r, f"Persegi panjang berukuran panjang {p} cm dan lebar {l} cm. Kelilingnya adalah …",
                 2 * (p + l),
                 f"Keliling = 2 × (panjang + lebar) = 2 × ({p} + {l}) = {2 * (p + l)} cm",
                 salah=[p * l, p + l, 2 * p + l], satuan=" cm")


def kl_luas_pp(r):
    p, l = _pp(r)
    return angka(r, f"Persegi panjang berukuran panjang {p} cm dan lebar {l} cm. Luasnya adalah …",
                 p * l, f"Luas = panjang × lebar = {p} × {l} = {p * l} cm²",
                 salah=[2 * (p + l), p + l, p * l + p], satuan=" cm²")


def kl_sisi_persegi(r):
    s = r.randint(4, 40)
    return angka(r, f"Keliling sebuah persegi adalah {4 * s} cm. Panjang sisinya adalah …", s,
                 f"Sisi = keliling : 4 = {4 * s} : 4 = {s} cm",
                 salah=[2 * s, 4 * s - 4], satuan=" cm")


def kl_lebar_pp(r):
    p, l = _pp(r)
    return angka(r, f"Luas sebuah persegi panjang {p * l} cm². Jika panjangnya {p} cm, lebarnya adalah …",
                 l, f"Lebar = luas : panjang = {p * l} : {p} = {l} cm",
                 salah=[p - l if p - l != l else l + 2], satuan=" cm")


def kl_keliling_segitiga(r):
    a, b = r.randint(5, 20), r.randint(5, 20)
    c = r.randint(abs(a - b) + 1, a + b - 1)
    return angka(r, f"Sebuah segitiga memiliki panjang sisi {a} cm, {b} cm, dan {c} cm. Kelilingnya adalah …",
                 a + b + c, f"Keliling segitiga = {a} + {b} + {c} = {a + b + c} cm",
                 salah=[a + b, 2 * (a + b + c)], satuan=" cm")


def kl_luas_segitiga(r):
    a, t = 2 * r.randint(2, 12), r.randint(3, 15)
    return angka(r, f"Sebuah segitiga memiliki alas {a} cm dan tinggi {t} cm. Luasnya adalah …",
                 a * t // 2,
                 f"Luas segitiga = (alas × tinggi) : 2 = ({a} × {t}) : 2 = {a * t // 2} cm²",
                 salah=[a * t, a + t, 2 * (a + t)], satuan=" cm²")


def kl_cerita(r):
    p, l = _pp(r)
    if r.random() < 0.5:
        return angka(r, f"Kebun Pak Hasan berbentuk persegi panjang dengan panjang {p} m dan lebar {l} m. "
                        f"Di sekeliling kebun akan dipasang pagar. Panjang pagar yang dibutuhkan adalah …",
                     2 * (p + l), f"Panjang pagar = keliling = 2 × ({p} + {l}) = {2 * (p + l)} m",
                     salah=[p * l, p + l], satuan=" m")
    return angka(r, f"Lantai kamar Sinta berbentuk persegi panjang dengan panjang {p} m dan lebar {l} m. "
                    f"Luas lantai kamar Sinta adalah …",
                 p * l, f"Luas = {p} × {l} = {p * l} m²",
                 salah=[2 * (p + l), p + l], satuan=" m²")


# --------------------------------------------------------------- bangun datar

_SISI = {"segitiga": 3, "persegi": 4, "persegi panjang": 4, "jajargenjang": 4, "trapesium": 4,
         "belah ketupat": 4, "layang-layang": 4, "segi lima": 5, "segi enam": 6, "segi delapan": 8}

_SIMETRI = {"persegi": 4, "persegi panjang": 2, "segitiga sama sisi": 3, "segitiga sama kaki": 1,
            "belah ketupat": 2, "layang-layang": 1, "jajargenjang": 0, "trapesium sama kaki": 1,
            "segi lima beraturan": 5, "segi enam beraturan": 6}

_CIRI = {
    "persegi": "memiliki empat sisi sama panjang dan empat sudut siku-siku",
    "persegi panjang": "memiliki empat sudut siku-siku dan sisi yang berhadapan sama panjang, "
                       "tetapi panjang dan lebarnya berbeda",
    "belah ketupat": "memiliki empat sisi sama panjang, tetapi sudut-sudutnya tidak siku-siku",
    "trapesium": "memiliki empat sisi dan tepat satu pasang sisi sejajar",
    "jajargenjang": "memiliki dua pasang sisi sejajar, sudut-sudutnya tidak siku-siku, "
                    "dan sisi yang berdekatan tidak sama panjang",
    "layang-layang": "memiliki dua pasang sisi berdekatan yang sama panjang dan tidak memiliki sisi sejajar",
    "segitiga": "memiliki tiga sisi dan tiga titik sudut",
    "lingkaran": "tidak memiliki titik sudut dan semua titik pada tepinya berjarak sama dari titik pusat",
}

_SIFAT = {  # bangun: (pernyataan benar, pernyataan salah)
    "persegi": (
        ["Keempat sisinya sama panjang", "Keempat sudutnya siku-siku", "Memiliki 4 sumbu simetri"],
        ["Memiliki tepat satu pasang sisi sejajar", "Memiliki 3 titik sudut", "Semua sudutnya lancip",
         "Tidak memiliki sumbu simetri", "Memiliki 5 sisi"]),
    "persegi panjang": (
        ["Sisi-sisi yang berhadapan sama panjang", "Keempat sudutnya siku-siku", "Memiliki 2 sumbu simetri"],
        ["Semua sudutnya tumpul", "Memiliki 5 sisi", "Tidak memiliki sisi sejajar",
         "Memiliki 3 titik sudut", "Semua sudutnya lancip"]),
    "segitiga sama sisi": (
        ["Ketiga sisinya sama panjang", "Ketiga sudutnya sama besar", "Memiliki 3 sumbu simetri"],
        ["Memiliki satu sudut siku-siku", "Memiliki 4 titik sudut", "Memiliki sepasang sisi sejajar",
         "Hanya dua sisinya yang sama panjang", "Memiliki satu sudut tumpul"]),
    "belah ketupat": (
        ["Keempat sisinya sama panjang", "Sudut-sudut yang berhadapan sama besar", "Memiliki 2 sumbu simetri"],
        ["Memiliki 3 sisi", "Tidak memiliki sisi sejajar", "Hanya memiliki satu pasang sisi sejajar",
         "Memiliki 5 titik sudut"]),
    "jajargenjang": (
        ["Sisi-sisi yang berhadapan sejajar dan sama panjang", "Sudut-sudut yang berhadapan sama besar"],
        ["Memiliki 3 titik sudut", "Hanya memiliki satu pasang sisi sejajar", "Tidak memiliki sisi sejajar",
         "Memiliki 6 sisi"]),
    "trapesium": (
        ["Memiliki tepat satu pasang sisi sejajar", "Memiliki 4 sisi dan 4 titik sudut"],
        ["Memiliki dua pasang sisi sejajar", "Memiliki 3 sisi", "Tidak memiliki sisi sejajar",
         "Memiliki 5 titik sudut"]),
    "layang-layang": (
        ["Memiliki dua pasang sisi berdekatan yang sama panjang", "Memiliki 1 sumbu simetri"],
        ["Memiliki dua pasang sisi sejajar", "Keempat sudutnya siku-siku", "Memiliki 3 titik sudut",
         "Memiliki 4 sumbu simetri"]),
}


# Gambar soal dibuat sebagai SVG di server; kolom "gambar" bersifat opsional.

def _svg(isi):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 150" role="img" '
            'aria-label="Gambar soal" fill="none" stroke="#3b5bdb" stroke-width="3" '
            'stroke-linejoin="round" stroke-linecap="round">' + isi + '</svg>')


def _poli(titik, isi="#e3e9ff"):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in titik)
    return f'<polygon points="{pts}" fill="{isi}"/>'


def _putus(a, b):
    return (f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
            f'stroke-dasharray="6 5" stroke-width="2"/>')


def _titik_poligon(n, skala=None, geser=None, jari=62, cx=110, cy=76):
    awal = -90 + (180 / n if n % 2 == 0 else 0)
    hasil = []
    for i in range(n):
        t = radians(awal + 360 * i / n + (geser[i] if geser else 0))
        j = jari * (skala[i] if skala else 1)
        hasil.append((cx + j * cos(t), cy + j * sin(t)))
    return hasil


def _bergambar(soal, gambar, kunci):
    soal["gambar"] = _svg(gambar)
    soal["kunci"] = kunci        # penanda agar gambar yang sama tidak muncul dua kali
    return soal


# -- jenis kurva

_JENIS_KURVA = ["terbuka sederhana", "terbuka tidak sederhana",
                "tertutup sederhana", "tertutup tidak sederhana"]

_ALASAN_KURVA = {
    "terbuka sederhana": "Ujung-ujung kurva tidak bertemu (terbuka) dan kurva tidak memotong dirinya sendiri (sederhana)",
    "terbuka tidak sederhana": "Ujung-ujung kurva tidak bertemu (terbuka), tetapi kurva memotong dirinya sendiri (tidak sederhana)",
    "tertutup sederhana": "Ujung-ujung kurva bertemu (tertutup) dan kurva tidak memotong dirinya sendiri (sederhana)",
    "tertutup tidak sederhana": "Ujung-ujung kurva bertemu (tertutup), tetapi kurva memotong dirinya sendiri (tidak sederhana)",
}

_BINTANG = " ".join(f"{110 + 62 * cos(radians(-90 + 144 * i)):.1f},{78 + 62 * sin(radians(-90 + 144 * i)):.1f}"
                    for i in range(5))

_GAMBAR_KURVA = [
    ("terbuka sederhana", '<path d="M20 95 C60 15 90 15 110 75 S170 130 200 50"/>'),
    ("terbuka sederhana", '<path d="M40 25 C40 140 180 140 180 25"/>'),
    ("terbuka sederhana", '<polyline points="20,115 60,40 100,105 140,40 195,95"/>'),
    ("terbuka sederhana", '<path d="M170 40 C120 5 45 30 45 75 C45 125 130 135 170 105"/>'),
    ("terbuka tidak sederhana", '<path d="M20 110 C90 110 160 20 110 20 C60 20 130 110 200 110"/>'),
    ("terbuka tidak sederhana", '<polyline points="30,120 175,40 175,120 45,35"/>'),
    ("terbuka tidak sederhana", '<polyline points="35,30 190,115 190,30 35,115"/>'),
    ("terbuka tidak sederhana", '<path d="M25 40 C150 40 150 125 105 125 C60 125 60 40 195 40"/>'),
    ("tertutup sederhana", '<ellipse cx="110" cy="75" rx="78" ry="48"/>'),
    ("tertutup sederhana", '<path d="M60 40 C100 0 185 30 172 82 C160 135 90 135 50 112 C18 95 28 60 60 40 Z"/>'),
    ("tertutup sederhana", '<polygon points="40,105 70,30 130,18 188,70 150,128"/>'),
    ("tertutup sederhana", '<path d="M110 48 C140 8 198 42 160 88 L110 132 L60 88 C22 42 80 8 110 48 Z"/>'),
    ("tertutup tidak sederhana",
     '<path d="M110 75 C150 20 202 40 202 75 C202 110 150 130 110 75 C70 20 18 40 18 75 C18 110 70 130 110 75 Z"/>'),
    ("tertutup tidak sederhana", '<polygon points="35,30 190,118 190,30 35,118"/>'),
    ("tertutup tidak sederhana", f'<polygon points="{_BINTANG}"/>'),
    ("tertutup tidak sederhana", '<polygon points="60,20 160,20 60,130 160,130"/>'),
]

_TEORI_KURVA = [
    ("Kurva yang ujung-ujungnya saling bertemu disebut kurva …", "tertutup",
     ["terbuka", "sederhana", "tidak sederhana"],
     "Kurva tertutup adalah kurva yang titik awal dan titik akhirnya bertemu"),
    ("Kurva yang ujung-ujungnya tidak saling bertemu disebut kurva …", "terbuka",
     ["tertutup", "sederhana", "tidak sederhana"],
     "Kurva terbuka adalah kurva yang titik awal dan titik akhirnya tidak bertemu"),
    ("Kurva yang tidak memotong dirinya sendiri disebut kurva …", "sederhana",
     ["tidak sederhana", "terbuka", "tertutup"],
     "Kurva sederhana tidak memiliki titik potong dengan dirinya sendiri"),
    ("Kurva yang memotong dirinya sendiri disebut kurva …", "tidak sederhana",
     ["sederhana", "terbuka", "tertutup"],
     "Kurva tidak sederhana memiliki titik potong dengan dirinya sendiri"),
]

_CONTOH_KURVA = [
    ("Lingkaran", "tertutup sederhana"), ("Bentuk angka 8", "tertutup tidak sederhana"),
    ("Bentuk huruf C", "terbuka sederhana"), ("Bentuk huruf S", "terbuka sederhana"),
    ("Bentuk huruf U", "terbuka sederhana"), ("Bentuk huruf O", "tertutup sederhana"),
    ("Sisi-sisi sebuah segitiga", "tertutup sederhana"),
    ("Sisi-sisi sebuah persegi panjang", "tertutup sederhana"),
]


def bd_kurva_gambar(r):
    i = r.randrange(len(_GAMBAR_KURVA))
    jenis, gambar = _GAMBAR_KURVA[i]
    soal = teks_pilihan(r, "Kurva pada gambar termasuk kurva …", jenis,
                        [j for j in _JENIS_KURVA if j != jenis], _ALASAN_KURVA[jenis])
    return _bergambar(soal, gambar, ("kurva", i))


def bd_kurva_teori(r):
    if r.random() < 0.4:
        teks, jawab, salah, bahas = r.choice(_TEORI_KURVA)
        return teks_pilihan(r, teks, jawab, salah, bahas)
    contoh, jenis = r.choice(_CONTOH_KURVA)
    return teks_pilihan(r, f"{contoh} termasuk contoh kurva …", jenis,
                        [j for j in _JENIS_KURVA if j != jenis], _ALASAN_KURVA[jenis])


# -- segi banyak beraturan dan tidak beraturan

_NAMA_SEGI = {3: "segitiga", 4: "segi empat", 5: "segi lima", 6: "segi enam",
              7: "segi tujuh", 8: "segi delapan"}


def _sudut_jelas(titik):
    """Benar bila tidak ada titik sudut yang nyaris lurus (agar sisi mudah dihitung)."""
    n = len(titik)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = titik[i - 1], titik[i], titik[(i + 1) % n]
        u, v = (ax - bx, ay - by), (cx - bx, cy - by)
        kos = (u[0] * v[0] + u[1] * v[1]) / (hypot(*u) * hypot(*v))
        if kos < -0.9 or hypot(*u) < 25:      # sudut > ±154° atau sisi terlalu pendek
            return False
    return True


def _segi_banyak(r, n, beraturan):
    if beraturan:
        return _titik_poligon(n)
    while True:
        skala = [r.uniform(0.5, 1) for _ in range(n)]
        titik = _titik_poligon(n, skala, [r.uniform(-0.2, 0.2) * 360 / n for _ in range(n)], jari=68)
        if max(skala) / min(skala) >= 1.6 and _sudut_jelas(titik):
            return titik


def bd_segi_banyak_gambar(r):
    n, beraturan = r.randint(3, 8), r.random() < 0.5
    sifat = lambda b: "beraturan" if b else "tidak beraturan"
    gambar = _poli(_segi_banyak(r, n, beraturan))
    alasan = ("semua sisinya sama panjang dan semua sudutnya sama besar, jadi beraturan" if beraturan
              else "sisi-sisinya tidak sama panjang, jadi tidak beraturan")
    if r.random() < 0.7:
        nama = lambda k, b: f"{_NAMA_SEGI[k]} {sifat(b)}"
        lain = [k for k in (n - 1, n + 1) if k in _NAMA_SEGI]
        soal = teks_pilihan(r, "Segi banyak pada gambar adalah …", nama(n, beraturan),
                            [nama(n, not beraturan)] + [nama(k, b) for k in lain for b in (True, False)],
                            f"Bangun tersebut memiliki {n} sisi dan {alasan}")
        return _bergambar(soal, gambar, ("segi", n, beraturan))
    soal = angka(r, "Banyak sisi segi banyak pada gambar adalah …", n,
                 f"Hitung sisinya satu per satu: ada {n} sisi, jadi bangun itu {_NAMA_SEGI[n]}",
                 langkah=[1, 2])
    return _bergambar(soal, gambar, ("sisi", n, beraturan))


_TEORI_SEGI = [
    ("Segi banyak beraturan adalah segi banyak yang …",
     "semua sisinya sama panjang dan semua sudutnya sama besar",
     ["semua sisinya berupa garis lengkung", "memiliki tepat empat sisi",
      "panjang sisi-sisinya berbeda-beda", "tidak memiliki titik sudut"],
     "Segi banyak beraturan: semua sisi sama panjang dan semua sudut sama besar"),
    ("Segi banyak tidak beraturan adalah segi banyak yang …",
     "sisi-sisinya tidak semuanya sama panjang atau sudut-sudutnya tidak semuanya sama besar",
     ["semua sisinya sama panjang dan semua sudutnya sama besar", "semua sisinya berupa garis lengkung",
      "tidak memiliki sisi", "berupa kurva terbuka"],
     "Jika ada sisi atau sudut yang berbeda ukurannya, segi banyak itu tidak beraturan"),
    ("Segi banyak adalah kurva tertutup sederhana yang semua sisinya berupa …",
     "garis lurus", ["garis lengkung", "lingkaran", "titik"],
     "Segi banyak (poligon) dibatasi oleh ruas-ruas garis lurus"),
]

_BERATURAN = ["persegi", "segitiga sama sisi", "segi lima beraturan", "segi enam beraturan"]
_TAK_BERATURAN = ["persegi panjang", "trapesium", "layang-layang", "jajargenjang",
                  "segitiga siku-siku", "segitiga sembarang"]

_BEDA_SEGI = [
    ("Pernyataan yang benar tentang perbedaan segi banyak beraturan dan tidak beraturan adalah …",
     "segi banyak beraturan semua sisi dan sudutnya sama besar, sedangkan tidak beraturan tidak",
     ["segi banyak beraturan selalu memiliki 4 sisi, sedangkan tidak beraturan 3 sisi",
      "segi banyak beraturan memiliki sisi lengkung, sedangkan tidak beraturan garis lurus",
      "segi banyak tidak beraturan selalu simetris, sedangkan beraturan tidak simetris"],
     "Segi banyak beraturan memiliki semua sisi sama panjang, semua sudut sama besar, dan bentuknya simetris"),
    ("Salah satu perbedaan segi banyak beraturan dengan segi banyak tidak beraturan adalah bentuk segi banyak beraturan selalu …",
     "simetris", ["memiliki sudut siku-siku", "memiliki empat sisi", "dibatasi garis lengkung"],
     "Segi banyak beraturan selalu berbentuk simetris, sedangkan segi banyak tidak beraturan tidak selalu simetris"),
    ("Mengapa persegi panjang termasuk segi banyak tidak beraturan meskipun keempat sudutnya sama besar?",
     "karena keempat sisinya tidak sama panjang",
     ["karena memiliki sisi lengkung", "karena sudutnya bukan siku-siku", "karena merupakan kurva terbuka"],
     "Segi banyak beraturan harus memiliki semua sisi sama panjang sekaligus semua sudut sama besar"),
    ("Mengapa belah ketupat (yang sudutnya bukan siku-siku) termasuk segi banyak tidak beraturan meskipun keempat sisinya sama panjang?",
     "karena keempat sudutnya tidak sama besar",
     ["karena sisinya berupa garis lengkung", "karena hanya memiliki tiga sisi", "karena tidak memiliki sudut"],
     "Pada belah ketupat, sepasang sudut lancip dan sepasang sudut tumpul sehingga tidak semua sudutnya sama besar"),
]

_CIRI_SEGITIGA = [
    ("memiliki tiga sisi sama panjang dan tiga sudut sama besar", "sama sisi",
     "Segitiga sama sisi memiliki 3 sisi sama panjang dan 3 sudut masing-masing 60°"),
    ("memiliki dua sisi sama panjang dan dua sudut sama besar", "sama kaki",
     "Ciri utama segitiga sama kaki adalah memiliki 2 sisi sama panjang dan 2 sudut alas sama besar"),
    ("memiliki tiga sisi yang panjangnya berbeda-beda", "sembarang",
     "Segitiga sembarang memiliki 3 sisi berbeda panjang dan 3 sudut berbeda besar"),
    ("memiliki satu sudut yang besarnya tepat 90°", "siku-siku",
     "Segitiga siku-siku memiliki satu sudut siku-siku (90°)"),
    ("memiliki ketiga sudut kurang dari 90°", "lancip",
     "Segitiga lancip memiliki ketiga sudut yang besarnya kurang dari 90°"),
    ("memiliki satu sudut yang besarnya lebih dari 90°", "tumpul",
     "Segitiga tumpul memiliki satu sudut tumpul (lebih dari 90°)"),
    ("memiliki satu sudut siku-siku dan dua sisi tegak yang sama panjang", "siku-siku sama kaki",
     "Segitiga siku-siku sama kaki memiliki sudut 90° dan dua sisi pengapitnya sama panjang"),
]


def bd_segi_banyak_pasangan(r):
    pilih = r.randrange(3)
    if pilih == 0:
        b1, b2 = r.sample(_BERATURAN, 2)
        t = r.sample(_TAK_BERATURAN, 6)
        salah = [f"{t[0]} dan {t[1]}", f"{t[2]} dan {t[3]}", f"{t[4]} dan {t[5]}",
                 f"{b1} dan {t[0]}"]
        return teks_pilihan(
            r, "Berikut ini yang merupakan contoh pasangan bangun segi banyak beraturan adalah …",
            f"{b1} dan {b2}", salah,
            f"Segi banyak beraturan memiliki semua sisi sama panjang dan semua sudut sama besar ({b1} & {b2})")
    if pilih == 1:
        t1, t2 = r.sample(_TAK_BERATURAN, 2)
        b = r.sample(_BERATURAN, 4)
        salah = [f"{b[0]} dan {b[1]}", f"{b[2]} dan {b[3]}", f"{b[0]} dan {t1}", f"{b[1]} dan {t2}"]
        return teks_pilihan(
            r, "Berikut ini yang merupakan contoh pasangan bangun segi banyak tidak beraturan adalah …",
            f"{t1} dan {t2}", salah,
            f"Pada {t1} dan {t2}, sisi atau sudutnya tidak semuanya sama besar")
    teks, jawab, salah, bahas = r.choice(_BEDA_SEGI)
    return teks_pilihan(r, teks, jawab, salah, bahas)


def bd_ciri_segitiga(r):
    ciri, jenis, bahas = r.choice(_CIRI_SEGITIGA)
    if jenis == "siku-siku sama kaki":
        salah = ["sama sisi", "sembarang", "tumpul", "lancip"]
    else:
        salah = [j for j in ("sama sisi", "sama kaki", "sembarang", "siku-siku", "lancip", "tumpul")
                 if j != jenis]
    return teks_pilihan(r, f"Segitiga yang {ciri} disebut segitiga …", jenis, salah, bahas)


def bd_segi_banyak_teori(r):
    pilih = r.randrange(4)
    if pilih == 0:
        teks, jawab, salah, bahas = r.choice(_TEORI_SEGI)
        return teks_pilihan(r, teks, jawab, salah, bahas)
    if pilih == 1:
        j = r.choice(_BERATURAN)
        return teks_pilihan(r, "Bangun berikut yang termasuk segi banyak beraturan adalah …", j,
                            r.sample(_TAK_BERATURAN, 3),
                            f"Pada {j}, semua sisi sama panjang dan semua sudut sama besar")
    if pilih == 2:
        j = r.choice(_TAK_BERATURAN)
        return teks_pilihan(r, "Bangun berikut yang termasuk segi banyak tidak beraturan adalah …", j,
                            r.sample(_BERATURAN, 3),
                            f"Pada {j}, sisi-sisinya tidak semuanya sama panjang atau "
                            f"sudut-sudutnya tidak semuanya sama besar")
    j = r.choice(["lingkaran", "setengah lingkaran", "oval"])
    return teks_pilihan(r, "Bangun berikut yang bukan segi banyak adalah …", j,
                        r.sample(_BERATURAN + _TAK_BERATURAN, 3),
                        f"Bangun {j} memiliki sisi lengkung, sedangkan segi banyak hanya dibatasi garis lurus")


# -- segitiga dan segiempat

_GAMBAR_SEGIEMPAT = {
    "persegi": [(60, 25), (160, 25), (160, 125), (60, 125)],
    "persegi panjang": [(30, 35), (190, 35), (190, 115), (30, 115)],
    "jajargenjang": [(30, 120), (150, 120), (190, 35), (70, 35)],
    "trapesium": [(25, 120), (195, 120), (150, 35), (80, 35)],
    "belah ketupat": [(110, 25), (195, 75), (110, 125), (25, 75)],
    "layang-layang": [(110, 12), (160, 55), (110, 140), (60, 55)],
}


def bd_segiempat_gambar(r):
    nama, titik = r.choice(list(_GAMBAR_SEGIEMPAT.items()))
    if r.random() < 0.5:
        titik = [(220 - x, y) for x, y in titik]
    soal = teks_pilihan(r, "Bangun segi empat pada gambar disebut …", nama,
                        [n for n in _GAMBAR_SEGIEMPAT if n != nama],
                        f"Bangun tersebut {_CIRI[nama]}, jadi disebut {nama}")
    return _bergambar(soal, _poli(titik), ("segiempat", nama))


def bd_segitiga_sudut(r):
    jenis = r.choice(["lancip", "siku-siku", "tumpul"])
    if jenis == "lancip":
        while True:
            a, b = r.randrange(50, 90, 5), r.randrange(50, 90, 5)
            if (a, b) != (60, 60):
                break
    elif jenis == "siku-siku":
        a, b = 90, r.randrange(20, 75, 5)
    else:
        a = r.randrange(95, 150, 5)
        b = r.randrange(10, 180 - a - 5, 5)
    sudut = [a, b, 180 - a - b]
    r.shuffle(sudut)
    alasan = {"lancip": "Ketiga sudutnya kurang dari 90°", "siku-siku": "Salah satu sudutnya tepat 90°",
              "tumpul": "Salah satu sudutnya lebih dari 90°"}[jenis]
    return teks_pilihan(
        r, f"Segitiga dengan besar sudut {sudut[0]}°, {sudut[1]}°, dan {sudut[2]}° termasuk segitiga …",
        jenis, [j for j in ("lancip", "siku-siku", "tumpul", "sama sisi") if j != jenis],
        f"{alasan}, jadi termasuk segitiga {jenis}")


# -- komposisi dan dekomposisi

def bd_dekomposisi_segitiga(r):
    n = r.randint(4, 8)
    titik = _titik_poligon(n)
    if r.random() < 0.5:
        garis = [_putus((110, 76), t) for t in titik]
        banyak, cara = n, "dari titik pusat ke setiap titik sudut"
    else:
        garis = [_putus(titik[0], t) for t in titik[2:-1]]
        banyak, cara = n - 2, "dari satu titik sudut ke titik sudut lainnya"
    soal = angka(r, f"Bangun {_NAMA_SEGI[n]} pada gambar diuraikan (didekomposisi) menjadi beberapa segitiga "
                    f"dengan garis putus-putus. Banyak segitiga yang terbentuk adalah …", banyak,
                 f"Garis ditarik {cara}. Hitung segitiganya: ada {banyak} segitiga",
                 salah=[n, n - 2, n - 1, n + 1], langkah=[1, 2])
    return _bergambar(soal, _poli(titik) + "".join(garis), ("dekomposisi", n, banyak))


def bd_komposisi_persegi(r):
    banyak = r.randint(4, 9)
    sel = {(0, 0)}
    while len(sel) < banyak:
        x, y = r.choice(sorted(sel))
        dx, dy = r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        if 0 <= x + dx - min(c[0] for c in sel) < 6 and abs(x + dx) < 6 and 0 <= y + dy < 4:
            sel.add((x + dx, y + dy))
    x0, x1 = min(c[0] for c in sel), max(c[0] for c in sel)
    y1 = max(c[1] for c in sel)
    sisi = 30
    ox, oy = 110 - (x1 - x0 + 1) * sisi / 2, 75 - (y1 + 1) * sisi / 2
    kotak = "".join(f'<rect x="{ox + (x - x0) * sisi:.0f}" y="{oy + y * sisi:.0f}" width="{sisi}" '
                    f'height="{sisi}" fill="#e3e9ff" stroke-width="2"/>' for x, y in sorted(sel))
    soal = angka(r, "Bangun pada gambar disusun (dikomposisi) dari beberapa persegi yang sama besar. "
                    "Banyak persegi penyusunnya adalah …", banyak,
                 f"Hitung perseginya satu per satu: ada {banyak} persegi", langkah=[1, 2])
    return _bergambar(soal, kotak, ("persegi", frozenset((x - x0, y) for x, y in sel)))


_SEGI6 = _titik_poligon(6)

_GAMBAR_SUSUN = [  # (jawaban, gambar)
    ("1 persegi dan 1 segitiga",
     _poli([(65, 60), (110, 12), (155, 60), (155, 140), (65, 140)]) + _putus((65, 60), (155, 60))),
    ("1 persegi panjang dan 2 segitiga",
     _poli([(10, 115), (45, 45), (175, 45), (210, 115)]) + _putus((45, 45), (45, 115)) + _putus((175, 45), (175, 115))),
    ("2 segitiga",
     _poli(_GAMBAR_SEGIEMPAT["belah ketupat"]) + _putus((25, 75), (195, 75))),
    ("2 persegi",
     _poli([(30, 35), (190, 35), (190, 115), (30, 115)]) + _putus((110, 35), (110, 115))),
    ("6 segitiga",
     _poli(_SEGI6) + "".join(_putus(_SEGI6[i], _SEGI6[i + 3]) for i in range(3))),
    ("1 persegi panjang dan 1 segitiga",
     _poli([(20, 45), (150, 45), (150, 20), (205, 75), (150, 130), (150, 105), (20, 105)])
     + _putus((150, 45), (150, 105))),
    ("4 persegi",
     _poli([(55, 20), (165, 20), (165, 130), (55, 130)]) + _putus((110, 20), (110, 130)) + _putus((55, 75), (165, 75))),
    ("4 segitiga",
     _poli([(55, 20), (165, 20), (165, 130), (55, 130)]) + _putus((55, 20), (165, 130)) + _putus((165, 20), (55, 130))),
    ("3 segitiga",
     _poli([(30, 120), (70, 40), (150, 40), (190, 120)]) + _putus((70, 40), (110, 120)) + _putus((150, 40), (110, 120))),
    ("1 persegi dan 2 segitiga",
     _poli([(15, 115), (65, 35), (145, 35), (195, 115)]) + _putus((65, 35), (65, 115)) + _putus((145, 35), (145, 115))),
]


def bd_susun_gambar(r):
    i = r.randrange(len(_GAMBAR_SUSUN))
    jawab, gambar = _GAMBAR_SUSUN[i]
    baku = lambda t: t.replace("persegi panjang", "persegi")   # persegi juga persegi panjang
    lain = [j for j, _ in _GAMBAR_SUSUN if baku(j) != baku(jawab)]
    soal = teks_pilihan(r, "Garis putus-putus menunjukkan cara menguraikan bangun pada gambar. "
                           "Bangun tersebut tersusun dari …", jawab, lain,
                        f"Hitung bangun-bangun penyusunnya: {jawab}")
    return _bergambar(soal, gambar, ("susun", i))


_TEORI_SUSUN = [
    ("Sebuah persegi dipotong sepanjang salah satu diagonalnya. Hasilnya adalah dua bangun …",
     "segitiga siku-siku", ["persegi", "persegi panjang", "trapesium", "segitiga sama sisi"],
     "Diagonal membagi persegi menjadi dua segitiga siku-siku yang sama besar"),
    ("Sebuah persegi panjang dipotong sepanjang salah satu diagonalnya. Hasilnya adalah dua bangun …",
     "segitiga siku-siku", ["persegi", "persegi panjang", "trapesium", "segitiga sama sisi"],
     "Diagonal membagi persegi panjang menjadi dua segitiga siku-siku yang sama besar"),
    ("Dua persegi yang sama besar digabungkan dengan menghimpitkan salah satu sisinya. Bangun yang terbentuk adalah …",
     "persegi panjang", ["persegi", "segitiga", "trapesium", "belah ketupat"],
     "Dua persegi berdampingan membentuk persegi panjang yang panjangnya dua kali lebarnya"),
    ("Dua segitiga sama sisi yang sama besar digabungkan dengan menghimpitkan salah satu sisinya. "
     "Bangun yang terbentuk adalah …",
     "belah ketupat", ["persegi", "persegi panjang", "trapesium", "segitiga"],
     "Keempat sisi bangun gabungan sama panjang, jadi terbentuk belah ketupat"),
    ("Tiga segitiga sama sisi yang sama besar disusun berjajar dan saling berhimpit sisinya. "
     "Bangun yang terbentuk adalah …",
     "trapesium", ["persegi", "persegi panjang", "belah ketupat", "segitiga"],
     "Tiga segitiga sama sisi berjajar membentuk trapesium sama kaki"),
    ("Enam segitiga sama sisi yang sama besar disusun mengelilingi satu titik pusat. Bangun yang terbentuk adalah …",
     "segi enam beraturan", ["segi lima beraturan", "persegi", "belah ketupat", "segi delapan beraturan"],
     "Enam segitiga sama sisi mengelilingi satu titik membentuk segi enam beraturan"),
    ("Empat persegi yang sama besar disusun dua baris dan dua kolom. Bangun yang terbentuk adalah …",
     "persegi", ["persegi panjang", "trapesium", "belah ketupat", "segi delapan"],
     "Susunan 2 × 2 persegi membentuk persegi yang lebih besar"),
    ("Sebuah belah ketupat dipotong sepanjang kedua diagonalnya. Banyak segitiga siku-siku yang terbentuk adalah …",
     "4", ["2", "3", "6"],
     "Kedua diagonal belah ketupat berpotongan tegak lurus dan membaginya menjadi 4 segitiga siku-siku"),
    ("Sebuah trapesium sama kaki dapat diuraikan menjadi satu persegi panjang dan dua …",
     "segitiga siku-siku", ["persegi", "segitiga sama sisi", "jajargenjang", "trapesium"],
     "Tarik garis tegak dari kedua ujung sisi atas: terbentuk 1 persegi panjang dan 2 segitiga siku-siku"),
    ("Sebuah jajargenjang dipotong sepanjang salah satu diagonalnya. Hasilnya adalah dua bangun …",
     "segitiga", ["persegi", "trapesium", "persegi panjang", "belah ketupat"],
     "Diagonal membagi jajargenjang menjadi dua segitiga yang sama besar"),
    ("Menggabungkan beberapa bangun datar menjadi satu bangun baru disebut …",
     "komposisi", ["dekomposisi", "simetri", "rotasi"],
     "Komposisi = menyusun/menggabungkan bangun; dekomposisi = menguraikan bangun"),
    ("Menguraikan satu bangun datar menjadi beberapa bangun yang lebih sederhana disebut …",
     "dekomposisi", ["komposisi", "simetri", "rotasi"],
     "Dekomposisi = menguraikan bangun; komposisi = menyusun/menggabungkan bangun"),
    ("Sebuah bangun persegi dapat disusun (komposisi) dari dua bangun datar berbentuk …",
     "segitiga siku-siku sama kaki", ["lingkaran", "segitiga tumpul", "trapesium sama kaki", "segitiga sama sisi"],
     "Jika persegi dipotong menurut garis diagonalnya, terbentuk dua segitiga siku-siku sama kaki"),
    ("Jika sebuah segi enam beraturan diuraikan (dekomposisi) melalui titik pusatnya menjadi 6 bagian yang sama besar, "
     "bangun datar yang terbentuk adalah …",
     "segitiga sama sisi", ["persegi", "segitiga siku-siku", "trapesium", "belah ketupat"],
     "Segi enam beraturan yang dibagi dari titik pusat ke 6 titik sudutnya membentuk 6 segitiga sama sisi"),
    ("Sebuah persegi panjang dapat disusun (komposisi) dari dua bangun datar berbentuk …",
     "persegi yang sama besar", ["lingkaran", "segi lima beraturan", "segitiga sama sisi", "trapesium"],
     "Dua persegi yang sama besar jika digabungkan sisinya membentuk persegi panjang"),
]


def bd_susun_teori(r):
    teks, jawab, salah, bahas = r.choice(_TEORI_SUSUN)
    return teks_pilihan(r, teks, jawab, salah, bahas)


def bd_sisi(r):
    bangun, n = r.choice(list(_SISI.items()))
    apa = r.choice(["sisi", "titik sudut"])
    return angka(r, f"Banyak {apa} pada bangun {bangun} adalah …", n,
                 f"Bangun {bangun} memiliki {n} sisi dan {n} titik sudut",
                 langkah=[1, 2, 3])


def bd_simetri(r):
    bangun, n = r.choice(list(_SIMETRI.items()))
    bahas = (f"Bangun {bangun} tidak memiliki sumbu simetri lipat" if n == 0 else
             f"Bangun {bangun} dapat dilipat tepat menutupi dirinya dengan {n} cara, jadi ada {n} sumbu simetri")
    return angka(r, f"Banyak sumbu simetri lipat pada bangun {bangun} adalah …", n, bahas,
                 langkah=[1, 2, 3])


def bd_nama(r):
    nama, ciri = r.choice(list(_CIRI.items()))
    return teks_pilihan(r, f"Bangun datar yang {ciri} adalah …", nama,
                        [n for n in _CIRI if n != nama],
                        f"Ciri tersebut adalah ciri bangun {nama}")


def bd_sifat(r):
    bangun, (benar, salah) = r.choice(list(_SIFAT.items()))
    return teks_pilihan(r, f"Pernyataan yang benar tentang bangun {bangun} adalah …",
                        r.choice(benar), salah,
                        f"Sifat {bangun}: {'; '.join(b.lower() for b in benar)}")


def bd_sudut_segitiga(r):
    a = r.randrange(20, 105, 5)
    b = r.randrange(20, 180 - a - 15, 5)
    c = 180 - a - b
    return angka(r, f"Dua sudut sebuah segitiga besarnya {a}° dan {b}°. Besar sudut yang ketiga adalah …", c,
                 f"Jumlah ketiga sudut segitiga 180°. Jadi 180° − {a}° − {b}° = {c}°",
                 salah=[a + b, 360 - a - b, c + 10, c - 10, 90], satuan="°")


def bd_jenis_segitiga(r):
    jenis = r.choice(["sama sisi", "sama kaki", "sembarang"])
    while True:
        if jenis == "sama sisi":
            sisi = [r.randint(3, 20)] * 3
        elif jenis == "sama kaki":
            k = r.randint(4, 20)
            sisi = [k, k, r.choice([x for x in range(2, 2 * k) if x != k])]
        else:
            sisi = sorted(r.sample(range(3, 21), 3))
        a, b, c = sorted(sisi)
        if a + b > c and a * a + b * b != c * c:
            break
    r.shuffle(sisi)
    alasan = {"sama sisi": "Ketiga sisinya sama panjang", "sama kaki": "Tepat dua sisinya sama panjang",
              "sembarang": "Ketiga sisinya berbeda panjang"}[jenis]
    return teks_pilihan(
        r, f"Segitiga dengan panjang sisi {sisi[0]} cm, {sisi[1]} cm, dan {sisi[2]} cm termasuk segitiga …",
        jenis, [j for j in ("sama sisi", "sama kaki", "sembarang", "siku-siku") if j != jenis],
        f"{alasan}, jadi termasuk segitiga {jenis}")


def bd_sisi_berhadapan(r):
    bangun = r.choice(["persegi panjang", "jajargenjang"])
    y = r.randint(3, 20)
    x = y + r.randint(2, 15)
    tanya, jawab, pasangan = r.choice([("CD", x, "AB"), ("AD", y, "BC")])
    return angka(r, f"Pada {bangun} ABCD, panjang AB = {x} cm dan BC = {y} cm. Panjang {tanya} adalah …", jawab,
                 f"Pada {bangun}, sisi yang berhadapan sama panjang. {tanya} berhadapan dengan {pasangan}, "
                 f"jadi {tanya} = {jawab} cm",
                 salah=[x, y, x + y, x - y if x - y != jawab else 2 * jawab], satuan=" cm")


# ----------------------------------------------------------------- pengukuran

SATUAN_UKUR = {  # subtopik: [(satuan besar, satuan kecil, faktor, batas atas bilangan)]
    "panjang": [("km", "m", 1000, 25), ("km", "hm", 10, 30), ("hm", "m", 100, 20), ("dam", "m", 10, 40),
                ("m", "dm", 10, 60), ("m", "cm", 100, 50), ("dm", "cm", 10, 60), ("cm", "mm", 10, 90)],
    "berat": [("kg", "gram", 1000, 20), ("kg", "ons", 10, 40), ("ons", "gram", 100, 30), ("kg", "dag", 100, 15),
              ("kuintal", "kg", 100, 30), ("ton", "kg", 1000, 12), ("ton", "kuintal", 10, 20)],
    "volume": [("liter", "ml", 1000, 15), ("kl", "liter", 1000, 9), ("hl", "liter", 100, 20),
               ("dal", "liter", 10, 40), ("liter", "dl", 10, 50), ("liter", "cl", 100, 20)],
    "waktu": [("jam", "menit", 60, 12), ("menit", "detik", 60, 15), ("hari", "jam", 24, 7),
              ("minggu", "hari", 7, 12), ("tahun", "bulan", 12, 9), ("abad", "tahun", 100, 9),
              ("windu", "tahun", 8, 9), ("dasawarsa", "tahun", 10, 9)],
    "kuantitas": [("lusin", "buah", 12, 12), ("kodi", "buah", 20, 9), ("rim", "lembar", 500, 8),
                  ("gros", "buah", 144, 5)],
}
_SIFAT_UKUR = {"panjang": "paling panjang", "berat": "paling berat", "volume": "paling banyak isinya",
               "waktu": "paling lama", "kuantitas": "paling banyak"}


def _uk_turun(daftar):
    def buat(r):
        besar, kecil, f, maks = r.choice(daftar)
        n = r.randint(2, maks)
        return angka(r, f"{n} {besar} = … {kecil}", n * f,
                     f"1 {besar} = {fmt(f)} {kecil}, jadi {n} {besar} = {n} × {fmt(f)} = {fmt(n * f)} {kecil}",
                     salah=[n * f * 10, n * f // 10 if n * f % 10 == 0 else n * f + f, n * f + f, n * f - f])
    return buat


def _uk_naik(daftar):
    def buat(r):
        besar, kecil, f, maks = r.choice(daftar)
        n = r.randint(2, maks)
        return angka(r, f"{fmt(n * f)} {kecil} = … {besar}", n,
                     f"1 {besar} = {fmt(f)} {kecil}, jadi {fmt(n * f)} {kecil} = {fmt(n * f)} : {fmt(f)} = {n} {besar}",
                     salah=[n * 10, n * f])
    return buat


def _bagian(r, f):
    """Bilangan satuan kecil yang kurang dari satu satuan besar."""
    return r.randrange(f // 20, f, f // 20) if f % 20 == 0 else r.randint(1, f - 1)


def _uk_gabung(daftar):
    def buat(r):
        besar, kecil, f, maks = r.choice(daftar)
        n, m = r.randint(1, min(maks, 9)), _bagian(r, f)
        return angka(r, f"{n} {besar} + {fmt(m)} {kecil} = … {kecil}", n * f + m,
                     f"{n} {besar} = {fmt(n * f)} {kecil}, lalu {fmt(n * f)} + {fmt(m)} = {fmt(n * f + m)} {kecil}",
                     salah=[n + m, n * 10 + m, n * f * 10 + m, n * f - m])
    return buat


def _uk_kurang(daftar):
    def buat(r):
        besar, kecil, f, maks = r.choice(daftar)
        n, m = r.randint(2, min(maks, 9)), _bagian(r, f)
        return angka(r, f"{n} {besar} − {fmt(m)} {kecil} = … {kecil}", n * f - m,
                     f"{n} {besar} = {fmt(n * f)} {kecil}, lalu {fmt(n * f)} − {fmt(m)} = {fmt(n * f - m)} {kecil}",
                     salah=[n * f + m, abs(n - m), n * f])
    return buat


def _uk_banding(daftar, sifat):
    def buat(r):
        besar, kecil, f, maks = r.choice(daftar)
        batas = min(maks, 6)
        nilai = set()
        while len(nilai) < 4:
            nilai.add(r.randint(1, batas) * f if r.random() < 0.5 else r.randint(f // 2 or 1, batas * f))
        tulis = {v: (f"{fmt(v // f)} {besar}" if v % f == 0 and r.random() < 0.7 else f"{fmt(v)} {kecil}")
                 for v in nilai}
        terbesar = max(nilai)
        rincian = ", ".join(f"{tulis[v]} = {fmt(v)} {kecil}" for v in sorted(nilai))
        return teks_pilihan(r, f"Manakah yang {sifat}?", tulis[terbesar],
                            [tulis[v] for v in nilai if v != terbesar],
                            f"Samakan satuannya dulu (1 {besar} = {fmt(f)} {kecil}): {rincian}. "
                            f"Yang {sifat} adalah {tulis[terbesar]}.")
    return buat


def _uk_butir(daftar):
    def buat(r):
        teks, jawab, salah, bahas = r.choice(daftar)
        return teks_pilihan(r, teks, jawab, r.sample(salah, 3), bahas)
    return buat


_BUTIR_UKUR = {
    "panjang": [
        ("Satuan yang tepat untuk mengukur jarak antarkota adalah …", "km", ["cm", "mm", "gram"],
         "Jarak antarkota sangat jauh, jadi diukur dengan kilometer (km)."),
        ("Satuan yang tepat untuk mengukur panjang pensil adalah …", "cm", ["km", "kg", "liter"],
         "Pensil pendek, jadi diukur dengan sentimeter (cm)."),
        ("Satuan yang tepat untuk mengukur tinggi pintu kelas adalah …", "m", ["km", "kg", "ml"],
         "Tinggi pintu sekitar 2 meter."),
        ("Satuan yang tepat untuk mengukur tebal sebuah buku adalah …", "mm", ["km", "hm", "liter"],
         "Tebal buku kecil sekali, jadi diukur dengan milimeter (mm)."),
        ("Alat untuk mengukur panjang meja adalah …", "meteran", ["timbangan", "gelas ukur", "jam"],
         "Panjang diukur dengan penggaris atau meteran."),
        ("Pada tangga satuan panjang, setiap turun satu tangga dikali …", "10", ["100", "1.000", "60"],
         "Tangga satuan panjang: km, hm, dam, m, dm, cm, mm. Setiap turun satu tangga dikali 10."),
        ("Setengah meter sama dengan … cm", "50", ["5", "500", "25"], "1 m = 100 cm, jadi setengah meter = 50 cm."),
    ],
    "berat": [
        ("Satuan yang tepat untuk mengukur berat sekarung beras adalah …", "kg", ["gram", "ml", "cm"],
         "Sekarung beras berat, biasanya diukur dengan kilogram (kg)."),
        ("Satuan yang tepat untuk mengukur berat sebutir permen adalah …", "gram", ["ton", "kuintal", "km"],
         "Permen sangat ringan, jadi diukur dengan gram."),
        ("Satuan yang tepat untuk mengukur berat sebuah truk adalah …", "ton", ["gram", "ons", "cm"],
         "Truk sangat berat, jadi diukur dengan ton."),
        ("Alat untuk mengukur berat badan adalah …", "timbangan", ["meteran", "gelas ukur", "termometer"],
         "Berat diukur dengan timbangan."),
        ("Setengah kilogram sama dengan … gram", "500", ["50", "5.000", "250"], "1 kg = 1.000 gram, setengahnya 500 gram."),
        ("1 pon sama dengan … gram", "500", ["100", "1.000", "250"], "1 pon = 0,5 kg = 500 gram."),
        ("1 ons sama dengan … gram", "100", ["10", "1.000", "50"], "1 ons = 1 hg = 100 gram."),
    ],
    "volume": [
        ("Satuan yang tepat untuk mengukur banyaknya air dalam ember adalah …", "liter", ["kg", "cm", "gram"],
         "Air dalam ember diukur dengan liter."),
        ("Satuan yang tepat untuk sekali minum obat sirup adalah …", "ml", ["kl", "liter", "kg"],
         "Sekali minum obat sirup hanya sedikit, misalnya 5 ml."),
        ("Satuan yang tepat untuk mengukur isi air dalam tangki besar penampung desa adalah …", "kl",
         ["ml", "cl", "gram"], "Air yang sangat banyak diukur dengan kiloliter (kl)."),
        ("Alat untuk mengukur volume air adalah …", "gelas ukur", ["timbangan", "meteran", "jam"],
         "Volume zat cair diukur dengan gelas ukur."),
        ("1 liter sama dengan … dm³", "1", ["10", "100", "1.000"], "1 liter = 1 dm³."),
        ("1 ml sama dengan … cc", "1", ["10", "100", "1.000"], "1 ml = 1 cc (cm³)."),
        ("Setengah liter sama dengan … ml", "500", ["50", "5.000", "250"], "1 liter = 1.000 ml, setengahnya 500 ml."),
    ],
    "waktu": [
        ("Satuan yang tepat untuk lama perjalanan dari Jakarta ke Bandung dengan mobil adalah …", "jam",
         ["detik", "abad", "windu"], "Perjalanan itu memakan waktu beberapa jam."),
        ("Satuan yang tepat untuk lama lari 100 meter adalah …", "detik", ["jam", "hari", "bulan"],
         "Lari 100 meter hanya berlangsung beberapa detik."),
        ("Alat untuk mengukur waktu adalah …", "jam", ["meteran", "timbangan", "gelas ukur"],
         "Waktu diukur dengan jam atau stopwatch."),
        ("Setengah jam sama dengan … menit", "30", ["50", "15", "60"], "1 jam = 60 menit, setengahnya 30 menit."),
        ("Seperempat jam sama dengan … menit", "15", ["25", "30", "45"], "1 jam = 60 menit, seperempatnya 15 menit."),
        ("1 tahun (bukan tahun kabisat) sama dengan … hari", "365", ["360", "366", "356"],
         "1 tahun biasa = 365 hari; tahun kabisat = 366 hari."),
        ("1 tahun sama dengan … minggu", "52", ["12", "48", "100"], "1 tahun kira-kira 52 minggu."),
    ],
    "kuantitas": [
        ("Satuan yang biasa dipakai untuk menghitung kertas dalam jumlah banyak adalah …", "rim",
         ["kodi", "lusin", "liter"], "1 rim = 500 lembar kertas."),
        ("Satuan yang biasa dipakai untuk menghitung kain atau pakaian dalam jumlah banyak adalah …", "kodi",
         ["rim", "liter", "gros"], "1 kodi = 20 helai."),
        ("Satuan yang biasa dipakai untuk menghitung piring atau gelas adalah …", "lusin",
         ["rim", "kodi", "ton"], "1 lusin = 12 buah."),
        ("1 gros sama dengan … lusin", "12", ["10", "20", "144"], "1 gros = 12 lusin = 144 buah."),
        ("Setengah lusin sama dengan … buah", "6", ["12", "5", "24"], "1 lusin = 12 buah, setengahnya 6 buah."),
    ],
}

PEMBANGKIT_UKUR = {
    kode: [_uk_turun(SATUAN_UKUR[kode]), _uk_naik(SATUAN_UKUR[kode]), _uk_gabung(SATUAN_UKUR[kode]),
           _uk_kurang(SATUAN_UKUR[kode]), _uk_banding(SATUAN_UKUR[kode], _SIFAT_UKUR[kode]),
           _uk_butir(_BUTIR_UKUR[kode])]
    for kode in SATUAN_UKUR
}


def uk_waktu(r):
    jam, menit = r.randint(6, 19), r.choice(range(0, 60, 5))
    lama = r.choice([20, 25, 35, 40, 45, 50, 55, 75, 90, 105])
    tulis = lambda t: f"{t // 60 % 24:02d}.{t % 60:02d}"
    awal = jam * 60 + menit
    return teks_pilihan(
        r, f"Dina mulai belajar pukul {tulis(awal)}. Ia belajar selama {lama} menit. "
           f"Dina selesai belajar pukul …",
        tulis(awal + lama),
        [tulis(awal + lama + s) for s in (-30, -15, -10, 10, 15, 30, 60)],
        f"{tulis(awal)} ditambah {lama} menit = pukul {tulis(awal + lama)}")


PEMBANGKIT_UKUR["waktu"] += [uk_waktu]

# -- pengukuran tambahan (alat ukur, penguraian satuan, penjumlahan satuan besar, soal cerita panjang & berat)

_ALAT_PANJANG = [
    ("Alat ukur panjang yang paling tepat untuk mengukur panjang papan tulis di kelas adalah …",
     "meteran pita / meteran gulung", ["jangka sorong", "mikrometer sekrup", "timbangan duduk"],
     "Papan tulis berukuran cukup panjang sehingga cocok diukur dengan meteran pita atau meteran gulung."),
    ("Alat ukur panjang yang paling tepat untuk mengukur panjang buku tulis atau pensil adalah …",
     "penggaris", ["meteran gulung", "mikrometer sekrup", "timbangan pasar"],
     "Buku tulis dan pensil berukuran pendek sehingga mudah diukur dengan penggaris."),
    ("Alat ukur panjang yang biasa dipakai penjahit untuk mengukur lingkar pinggang atau panjang kain adalah …",
     "meteran pita", ["penggaris kayu", "jangka sorong", "neraca"],
     "Meteran pita bersifat lentur sehingga cocok untuk mengukur tubuh dan kain."),
    ("Alat ukur panjang yang biasa digunakan tukang bangunan untuk mengukur panjang ruangan adalah …",
     "meteran gulung (rol meter)", ["penggaris 15 cm", "mikrometer sekrup", "timbangan badan"],
     "Tukang bangunan memakai meteran gulung karena dapat mengukur panjang hingga beberapa meter."),
    ("Alat ukur panjang yang digunakan untuk mengukur ketebalan kawat atau kertas yang sangat tipis adalah …",
     "mikrometer sekrup", ["meteran gulung", "penggaris", "timbangan bebek"],
     "Mikrometer sekrup dapat mengukur benda sangat tipis dengan ketelitian tinggi."),
    ("Alat ukur panjang yang digunakan untuk mengukur diameter cincin atau kelereng adalah …",
     "jangka sorong", ["meteran pita", "timbangan duduk", "penggaris kayu"],
     "Jangka sorong dapat mengukur diameter luar dan dalam benda kecil secara teliti."),
]

_ALAT_BERAT = [
    ("Alat ukur berat yang biasa digunakan pedagang di pasar untuk menimbang buah atau sayuran "
     "menggunakan anak timbangan adalah …",
     "timbangan bebek (pasar)", ["neraca", "timbangan badan", "penggaris"],
     "Timbangan bebek (timbangan pasar) menggunakan anak timbangan kuningan atau besi."),
    ("Alat ukur berat yang biasa digunakan untuk menimbang perhiasan emas dengan ketelitian tinggi adalah …",
     "neraca", ["timbangan badan", "timbangan duduk", "meteran"],
     "Neraca (timbangan emas) sangat teliti untuk menimbang benda yang ringan."),
    ("Alat ukur berat yang digunakan untuk mengukur berat tubuh seseorang adalah …",
     "timbangan badan", ["timbangan bebek", "neraca", "penggaris"],
     "Timbangan badan khusus dirancang untuk menimbang berat badan manusia."),
    ("Alat ukur berat yang biasa digunakan di dapur untuk menimbang tepung atau gula saat membuat kue adalah …",
     "timbangan kue (dapur)", ["timbangan badan", "timbangan duduk", "jangka sorong"],
     "Timbangan kue/dapur cocok untuk menimbang bahan makanan dalam satuan gram."),
    ("Alat ukur berat yang digunakan untuk menimbang benda berat seperti sekarung beras adalah …",
     "timbangan duduk (karung)", ["neraca", "timbangan kue", "meteran pita"],
     "Timbangan duduk mampu menimbang benda berat hingga puluhan atau ratusan kilogram."),
    ("Alat ukur berat yang sering digunakan di posyandu untuk menimbang berat bayi adalah …",
     "timbangan dacin (gantung)", ["neraca", "timbangan duduk", "penggaris"],
     "Timbangan dacin (timbangan gantung) biasa dipakai di posyandu untuk menimbang balita."),
]


def uk_urai_panjang(r):
    m = r.randint(1, 9)
    cm = r.choice([10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95])
    total = m * 100 + cm
    if r.random() < 0.5:
        teks = f"{total} cm = …"
    elif m == 1 and cm <= 75:
        nama = r.choice(_NAMA)
        teks = f"Tinggi badan {nama} adalah {total} cm. Tinggi badan {nama} sama dengan …"
    else:
        nama = r.choice(_NAMA)
        benda = r.choice(["pita", "tali", "kain", "papan"])
        teks = f"Panjang {benda} milik {nama} adalah {total} cm. Panjang {benda} tersebut sama dengan …"
    jawab = f"{m} m {cm} cm"
    salah = [
        f"{m * 10} m {cm} cm",
        f"{m} m {cm // 10} cm" if cm % 10 == 0 else f"{m} m {cm + 10 if cm < 90 else cm - 10} cm",
        f"{total // 10} m" if total % 10 == 0 else f"{m + 1} m {cm} cm",
        f"{cm} m {m} cm",
        f"{m + 1} m {100 - cm} cm",
    ]
    return teks_pilihan(
        r, teks, jawab, salah,
        f"{total} cm = {m * 100} cm + {cm} cm = {m} m {cm} cm (karena 1 m = 100 cm)")


def uk_urai_berat(r):
    kg = r.randint(1, 9)
    gr = r.choice([100, 150, 200, 250, 300, 350, 400, 450, 500, 600, 750, 800, 900])
    total = kg * 1000 + gr
    if r.random() < 0.5:
        teks = f"{fmt(total)} gram = …"
    else:
        benda = r.choice(["paket", "buah", "belanjaan", "tepung", "gula"])
        teks = f"Berat {benda} adalah {fmt(total)} gram. Berat {benda} tersebut sama dengan …"
    jawab = f"{kg} kg {gr} gram"
    salah = [
        f"{kg * 10} kg {gr} gram",
        f"{kg} kg {gr // 10} gram",
        f"{kg + 1} kg {gr} gram",
        f"{kg} kg {gr + 50} gram",
        f"{total // 100} kg",
    ]
    return teks_pilihan(
        r, teks, jawab, salah,
        f"{fmt(total)} gram = {fmt(kg * 1000)} gram + {gr} gram = {kg} kg {gr} gram (karena 1 kg = 1.000 gram)")


def uk_gabung_besar_panjang(r):
    if r.random() < 0.65:
        a, b = r.randint(1, 15), r.randint(1, 9)
        return angka(
            r, f"{a} m + {fmt(b * 100)} cm = … m", a + b,
            f"1 m = 100 cm, jadi {fmt(b * 100)} cm = {b} m. Maka {a} m + {b} m = {a + b} m",
            salah=[a + b * 10, a + b * 100, a * 10 + b, abs(a - b)])
    a, b = r.randint(1, 10), r.randint(1, 8)
    return angka(
        r, f"{a} km + {fmt(b * 1000)} m = … km", a + b,
        f"1 km = 1.000 m, jadi {fmt(b * 1000)} m = {b} km. Maka {a} km + {b} km = {a + b} km",
        salah=[a + b * 10, a + b * 100, a * 10 + b, abs(a - b)])


def uk_gabung_besar_berat(r):
    if r.random() < 0.65:
        a, b = r.randint(1, 15), r.randint(1, 9)
        return angka(
            r, f"{a} kg + {b * 10} ons = … kg", a + b,
            f"1 kg = 10 ons, jadi {b * 10} ons = {b} kg. Maka {a} kg + {b} kg = {a + b} kg",
            salah=[a + b * 10, a * 10 + b, abs(a - b), a + b + 10])
    a, b = r.randint(1, 12), r.randint(1, 8)
    return angka(
        r, f"{a} kg + {fmt(b * 1000)} gram = … kg", a + b,
        f"1 kg = 1.000 gram, jadi {fmt(b * 1000)} gram = {b} kg. Maka {a} kg + {b} kg = {a + b} kg",
        salah=[a + b * 10, a + b * 100, a * 10 + b, abs(a - b)])


def uk_cerita_panjang(r):
    if r.random() < 0.5:
        nama = r.choice(_NAMA)
        benda = r.choice(["tali pramuka", "pita", "benang layangan", "kayu", "kain"])
        m = r.randint(1, 9)
        cm = r.choice([15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 75, 80, 85])
        jawab = m * 100 + cm
        return angka(
            r, f"Panjang {benda} milik {nama} adalah {m} m lebih {cm} cm. "
               f"Jika dinyatakan dalam satuan cm, panjang {benda} {nama} adalah …",
            jawab, f"{m} m = {m * 100} cm. Jadi, {m * 100} cm + {cm} cm = {jawab} cm",
            salah=[m * 1000 + cm, jawab * 10, m + cm, m * 10 + cm], satuan=" cm")
    n1, n2 = r.sample(_NAMA, 2)
    benda = r.choice(["pita", "tali", "benang", "kain"])
    m = r.randint(2, 5)
    cm = r.choice([10, 20, 25, 30, 40, 50, 60, 70, 75, 80])
    p1 = m * 100 + cm
    selisih = r.choice([20, 25, 30, 40, 50, 60, 70, 75, 80, 90, 110, 120])
    p2 = p1 - selisih
    return angka(
        r, f"Panjang {benda} {n1} {m} m {cm} cm, sedangkan panjang {benda} {n2} {p2} cm. "
           f"Selisih panjang {benda} mereka berdua adalah …",
        selisih, f"Panjang {benda} {n1} = {m} m {cm} cm = {p1} cm. Selisih = {p1} cm − {p2} cm = {selisih} cm",
        salah=[selisih + 10, selisih + 100, p1 + p2, selisih + 20], satuan=" cm")


def uk_cerita_berat(r):
    mode = r.randrange(3)
    if mode == 0:
        b1, b2 = r.choice([("gula pasir", "tepung terigu"), ("beras", "gula merah"),
                           ("kentang", "wortel"), ("apel", "jeruk"), ("ikan", "udang")])
        kg = r.randint(1, 6)
        gr = r.choice([200, 250, 300, 400, 500, 600, 750, 800])
        jawab = kg * 1000 + gr
        return angka(
            r, f"Ibu membeli {kg} kg {b1} dan {gr} gram {b2}. Berat seluruh belanjaan Ibu adalah …",
            jawab, f"{kg} kg = {fmt(kg * 1000)} gram. Total = {fmt(kg * 1000)} + {gr} = {fmt(jawab)} gram",
            salah=[kg * 100 + gr, kg + gr, kg * 1000 + gr * 10, (kg + gr // 100) * 1000], satuan=" gram")
    if mode == 1:
        benda, singkat = r.choice([
            ("sebuah semangka", "semangka"), ("sebuah melon", "melon"), ("sebuah labu", "labu"),
            ("sebuah nangka", "nangka"), ("sebuah durian", "durian"),
            ("sekeranjang mangga", "mangga"), ("sekarung kentang", "kentang"),
        ])
        kg = r.randint(2, 12)
        ons = kg * 10
        return angka(
            r, f"Berat {benda} adalah {ons} ons. Berat {singkat} tersebut dalam satuan kg adalah …",
            kg, f"1 kg = 10 ons, maka {ons} ons = {ons} : 10 = {kg} kg",
            salah=[ons, ons * 10, kg + 10], satuan=" kg")
    tokoh = r.choice(["Ayah", "Pak Budi", "Pak Tani", "Paman", "Kakek"])
    hasil = r.choice(["jeruk", "mangga", "rambutan", "apel", "salak", "duku"])
    half = r.choice([0, 5])
    k1, k2 = r.randint(1, 3), r.randint(1, 3)
    ons = k1 * 10 + half
    gr = k2 * 1000 + half * 100
    beri = k1 + k2 + (1 if half else 0)
    sisa = r.randint(1, 6)
    awal = beri + sisa
    kg1 = f"{k1},5" if half else str(k1)
    kg2 = f"{k2},5" if half else str(k2)
    return angka(
        r, f"{tokoh} memanen {awal} kg {hasil}. Sebanyak {ons} ons {hasil} diberikan kepada nenek, "
           f"dan {fmt(gr)} gram dibagikan kepada tetangga. Sisa {hasil} {tokoh} sekarang adalah …",
        sisa, f"{ons} ons = {kg1} kg dan {fmt(gr)} gram = {kg2} kg. "
              f"Total dibagikan = {kg1} + {kg2} = {beri} kg. Sisa = {awal} kg − {beri} kg = {sisa} kg",
        salah=[sisa + 1, sisa + 2, awal - k1 - k2, beri], satuan=" kg")


PEMBANGKIT_UKUR["panjang"] += [uk_urai_panjang, uk_gabung_besar_panjang, uk_cerita_panjang]
PEMBANGKIT_UKUR["berat"] += [uk_urai_berat, uk_gabung_besar_berat, uk_cerita_berat]


# ---------------------------------------------------------------- soal cerita

_NAMA = ["Andi", "Budi", "Citra", "Dewi", "Eko", "Fitri", "Gilang", "Hana", "Indra",
         "Joko", "Kiki", "Lina", "Made", "Nisa", "Putu", "Rani", "Sari", "Tono", "Wayan", "Yuni"]
_BENDA = ["kelereng", "pensil", "buku tulis", "permen", "stiker", "jeruk", "kue", "manik-manik"]
_WADAH = ["kotak", "kantong", "keranjang", "dus"]
_RIBU = [1000, 2000]


def sc_tambah(r):
    a, b, c = r.randint(1200, 6000), r.randint(300, 2500), r.randint(100, 900)
    return angka(r, f"Perpustakaan sekolah memiliki {fmt(a)} buku. Tahun ini perpustakaan membeli "
                    f"{fmt(b)} buku dan menerima sumbangan {fmt(c)} buku. Jumlah buku sekarang adalah …",
                 a + b + c, f"{fmt(a)} + {fmt(b)} + {fmt(c)} = {fmt(a + b + c)} buku",
                 salah=[a + b, a + b - c], satuan=" buku")


def sc_kurang(r):
    a = r.randint(800, 5000)
    b = r.randint(150, a - 200)
    return angka(r, f"Seorang peternak mengumpulkan {fmt(a)} butir telur. Sebanyak {fmt(b)} butir "
                    f"sudah terjual. Sisa telur peternak itu adalah …",
                 a - b, f"{fmt(a)} − {fmt(b)} = {fmt(a - b)} butir",
                 salah=[a + b], satuan=" butir")


def sc_kali(r):
    n, benda, wadah = r.choice(_NAMA), r.choice(_BENDA), r.choice(_WADAH)
    k, isi = r.randint(6, 25), r.randint(8, 36)
    return angka(r, f"{n} memiliki {k} {wadah} {benda}. Setiap {wadah} berisi {isi} {benda}. "
                    f"Jumlah {benda} {n} seluruhnya adalah …",
                 k * isi, f"{k} × {isi} = {fmt(k * isi)} {benda}",
                 salah=[k + isi, k * isi + k, k * isi - isi])


def sc_bagi(r):
    n, benda = r.choice(_NAMA), r.choice(_BENDA)
    k, q = r.randint(4, 12), r.randint(6, 30)
    return angka(r, f"{n} memiliki {k * q} {benda} yang dibagikan sama banyak kepada {k} temannya. "
                    f"Setiap teman mendapat …",
                 q, f"{k * q} : {k} = {q} {benda}", salah=[k * q - k, q + k])


def sc_harga(r):
    n = r.choice(_NAMA)
    k, harga = r.randint(3, 12), r.randint(3, 15) * 500
    return angka(r, f"{n} membeli {k} buku tulis. Harga satu buku tulis Rp{fmt(harga)}. "
                    f"Uang yang harus dibayar {n} adalah …",
                 k * harga, f"{k} × Rp{fmt(harga)} = Rp{fmt(k * harga)}",
                 salah=[k * harga + harga, k * harga - harga, k * harga + 1000, harga + k * 100],
                 awalan="Rp", langkah=_RIBU)


def sc_kembalian(r):
    n = r.choice(_NAMA)
    bayar = r.choice([20000, 50000, 100000])
    harga = r.randint(5, bayar // 500 - 3) * 500
    return angka(r, f"{n} membeli alat tulis seharga Rp{fmt(harga)}. Ia membayar dengan uang "
                    f"Rp{fmt(bayar)}. Uang kembalian yang diterima {n} adalah …",
                 bayar - harga, f"Rp{fmt(bayar)} − Rp{fmt(harga)} = Rp{fmt(bayar - harga)}",
                 salah=[bayar - harga + 1000, bayar - harga - 1000, bayar - harga + 500, bayar + harga],
                 awalan="Rp", langkah=_RIBU)


def sc_dua_langkah(r):
    k, berat = r.randint(8, 30), r.choice([20, 25, 40, 50])
    jual = r.randint(5, k * berat // 10 - 2) * 5
    return angka(r, f"Pak Tani memanen {k} karung beras. Setiap karung beratnya {berat} kg. "
                    f"Sebanyak {fmt(jual)} kg beras dijual. Sisa beras Pak Tani adalah …",
                 k * berat - jual,
                 f"{k} × {berat} = {fmt(k * berat)} kg, lalu {fmt(k * berat)} − {fmt(jual)} = {fmt(k * berat - jual)} kg",
                 salah=[k * berat, k * berat + jual], satuan=" kg")


def sc_bus(r):
    k, isi, lebih = r.randint(3, 9), r.randint(28, 55), r.randint(3, 20)
    return angka(r, f"Siswa kelas 4 pergi berwisata menggunakan {k} bus. Setiap bus berisi {isi} siswa. "
                    f"Ada pula {lebih} siswa yang naik mobil. Jumlah seluruh siswa yang ikut adalah …",
                 k * isi + lebih, f"({k} × {isi}) + {lebih} = {k * isi} + {lebih} = {k * isi + lebih} siswa",
                 salah=[k * isi, k * (isi + lebih), k + isi + lebih], satuan=" siswa")


def sc_tabung(r):
    n = r.choice(_NAMA)
    hari, uang = r.randint(6, 30), r.randint(2, 10) * 500
    return angka(r, f"{n} menabung Rp{fmt(uang)} setiap hari. Jumlah tabungan {n} setelah {hari} hari adalah …",
                 hari * uang, f"{hari} × Rp{fmt(uang)} = Rp{fmt(hari * uang)}",
                 salah=[hari * uang + uang, hari * uang - uang, hari * uang + 2 * uang, hari * uang + 5000],
                 awalan="Rp", langkah=_RIBU)


def sc_rata(r):
    k, q = r.randint(4, 9), r.randint(12, 45)
    a = r.randint(q, k * q - q)
    b = k * q - a
    return angka(r, f"Bu Ani memetik {a} buah mangga pada pagi hari dan {b} buah pada sore hari. "
                    f"Semua mangga dimasukkan sama banyak ke dalam {k} keranjang. Isi setiap keranjang adalah …",
                 q, f"{a} + {b} = {k * q}, lalu {k * q} : {k} = {q} buah",
                 salah=[k * q, q + k], satuan=" buah")


def sc_lari(r):
    n = r.choice(_NAMA)
    k, m = r.randint(3, 12), r.choice([150, 200, 250, 300, 400])
    return angka(r, f"{n} berlari mengelilingi lapangan sebanyak {k} kali. Keliling lapangan {m} m. "
                    f"Jarak yang ditempuh {n} adalah …",
                 k * m, f"{k} × {m} = {fmt(k * m)} m",
                 salah=[k * m + m, k * m - m, k + m], satuan=" m")


# ------------------------------------------------------------------- perakit

PEMBANGKIT = {
    "tambah-kurang": [tk_tambah, tk_tambah_besar, tk_kurang, tk_hilang_tambah, tk_hilang_kurang, tk_campur],
    "perkalian": [kali_1, kali_2, kali_3, kali_10, kali_hilang, kali_tiga],
    "pembagian": [bagi_1, bagi_2, bagi_sisa, bagi_hilang, bagi_10, bagi_campur],
    "pecahan": [pc_senilai, pc_senilai_pilih, pc_sederhana, pc_tambah, pc_kurang, pc_banding,
                pc_urut, pc_tanda, pc_campuran, pc_desimal, pc_desimal_ke_pecahan, pc_persen, pc_dari],
    "kpk-fpb": [kf_kpk, kf_fpb, kf_faktor, kf_kelipatan, kf_prima, kf_faktorisasi, kf_banyak_faktor],
    "pembulatan": [nt_bulat, nt_nilai_angka, nt_tempat, nt_taksir, nt_banding, nt_panjang],
    "keliling-luas": [kl_keliling_persegi, kl_luas_persegi, kl_keliling_pp, kl_luas_pp, kl_sisi_persegi,
                      kl_lebar_pp, kl_keliling_segitiga, kl_luas_segitiga, kl_cerita],
    "bangun-datar": [
        # jenis kurva
        bd_kurva_gambar, bd_kurva_gambar, bd_kurva_teori,
        # segi banyak beraturan dan tidak beraturan
        bd_segi_banyak_gambar, bd_segi_banyak_gambar, bd_segi_banyak_teori, bd_segi_banyak_pasangan, bd_sisi, bd_simetri,
        # segitiga dan segiempat
        bd_jenis_segitiga, bd_ciri_segitiga, bd_segitiga_sudut, bd_sudut_segitiga, bd_segiempat_gambar, bd_nama, bd_sifat,
        bd_sisi_berhadapan,
        # komposisi dan dekomposisi
        bd_dekomposisi_segitiga, bd_komposisi_persegi, bd_susun_gambar, bd_susun_teori, bd_susun_teori,
    ],
    "pengukuran": [buat for daftar in PEMBANGKIT_UKUR.values() for buat in daftar],
    "soal-cerita": [sc_tambah, sc_kurang, sc_kali, sc_bagi, sc_harga, sc_kembalian, sc_dua_langkah,
                    sc_bus, sc_tabung, sc_rata, sc_lari],
}

_SATUAN_ASESMEN = [
    ("m", "cm", 100, 50), ("km", "m", 1000, 25),
    ("kg", "gram", 1000, 20), ("kg", "ons", 10, 40), ("ons", "gram", 100, 30),
]

# Kisi-kisi Asesmen Matematika Kelas 4: pecahan, bangun datar, dan pengukuran panjang & berat.
PEMBANGKIT_ASESMEN = {
    "pecahan": [
        pc_urut, pc_urut, pc_tanda, pc_tanda, pc_senilai_pilih, pc_senilai,
        pc_desimal, pc_desimal_ke_pecahan, pc_persen, pc_persen,
    ],
    "bangun-datar": [
        bd_segi_banyak_teori, bd_segi_banyak_pasangan, bd_segi_banyak_pasangan, bd_segi_banyak_gambar,
        bd_ciri_segitiga, bd_ciri_segitiga, bd_jenis_segitiga, bd_nama, bd_nama,
        bd_segiempat_gambar, bd_susun_teori, bd_susun_teori, bd_dekomposisi_segitiga, bd_susun_gambar,
    ],
    "pengukuran": [
        _uk_butir(_ALAT_PANJANG), _uk_butir(_ALAT_BERAT),
        uk_urai_panjang, uk_urai_panjang, uk_urai_berat,
        uk_gabung_besar_panjang, uk_gabung_besar_berat, uk_gabung_besar_berat,
        uk_cerita_panjang, uk_cerita_panjang,
        uk_cerita_berat, uk_cerita_berat,
        _uk_turun(_SATUAN_ASESMEN), _uk_naik(_SATUAN_ASESMEN),
    ],
}

KODE_TOPIK = [t["kode"] for t in TOPIK]


def nama_topik(kode):
    return next((t["nama"] for t in TOPIK if t["kode"] == kode), kode)


def rakit(pembangkit, topik, kode_campuran, jumlah, r):
    """Susun ``jumlah`` soal berbeda dari kumpulan ``pembangkit`` untuk satu topik."""
    if topik == kode_campuran:
        kode = list(pembangkit)
        r.shuffle(kode)
        urutan = [kode[i % len(kode)] for i in range(jumlah)]
        r.shuffle(urutan)
    else:
        urutan = [topik] * jumlah

    hasil, terpakai = [], set()
    for kode in urutan:
        for _ in range(300):
            soal = r.choice(pembangkit[kode])(r)
            kunci = soal.pop("kunci", (soal["teks"], soal.get("bacaan")))
            if kunci not in terpakai and soal.get("gambar") not in terpakai:
                break
        else:
            raise RuntimeError(f"gagal membuat soal unik untuk topik {kode}")
        terpakai.update({kunci, soal.get("gambar", kunci)})
        hasil.append(soal)

    # Soal dengan bacaan yang sama dikumpulkan berurutan agar bacaan cukup dibaca sekali.
    posisi = {}
    for soal in hasil:
        if "bacaan" in soal:
            posisi.setdefault(soal["bacaan"], len(posisi))
    if posisi:
        awal = next(i for i, soal in enumerate(hasil) if "bacaan" in soal)
        berbacaan = sorted((s for s in hasil if "bacaan" in s), key=lambda s: posisi[s["bacaan"]])
        lain = [s for s in hasil if "bacaan" not in s]
        hasil = lain[:awal] + berbacaan + lain[awal:]
    return hasil


def buat_latihan(topik, jumlah=JUMLAH_SOAL, rng=None, subtopik=None):
    """Buat ``jumlah`` soal matematika berbeda untuk satu topik (atau 'campuran').

    Untuk topik pengukuran, ``subtopik`` berisi kode subtopik yang dipilih (bawaan: semuanya);
    soal dibagi rata di antara subtopik itu.
    """
    if topik not in KODE_TOPIK:
        raise ValueError(f"topik tidak dikenal: {topik}")
    r = rng or random.Random()
    if topik == "pengukuran":
        pilihan = list(subtopik or PEMBANGKIT_UKUR)
        if not set(pilihan) <= set(PEMBANGKIT_UKUR):
            raise ValueError(f"subtopik tidak dikenal: {pilihan}")
        return rakit({k: PEMBANGKIT_UKUR[k] for k in pilihan}, "_", "_", jumlah, r)
    if subtopik:
        raise ValueError(f"topik {topik} tidak memiliki subtopik")
    if topik == "asesmen":
        return rakit(PEMBANGKIT_ASESMEN, "_", "_", jumlah, r)
    return rakit(PEMBANGKIT, topik, "campuran", jumlah, r)
