"""Alat bantu bersama untuk semua pembangkit soal di Bintang Kelas.

Setiap pembangkit menerima objek ``random.Random`` dan mengembalikan dict:
    {"teks": str, "pilihan": [str × 4], "benar": indeks, "pembahasan": str}
ditambah "gambar" (SVG) atau "bacaan" (teks bacaan) bila ada.
"""

import random

JUMLAH_SOAL = 20


def fmt(n):
    """Tulis bilangan bulat gaya Indonesia: 12500 -> '12.500'."""
    return f"{n:,}".replace(",", ".")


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


def tandai_kunci(soal, *kunci):
    """Beri penanda keunikan untuk soal yang teks pertanyaannya bisa sama."""
    soal["kunci"] = kunci
    return soal


def dari_butir(daftar):
    """Pembangkit dari daftar butir tetap (teks, jawaban, pengecoh, pembahasan)."""
    def buat(r):
        teks, jawab, salah, bahas = r.choice(daftar)
        return teks_pilihan(r, teks, jawab, r.sample(salah, 3), bahas)
    return buat


def svg(isi):
    """Bungkus elemen SVG dalam kanvas standar 220×150."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 150" role="img" '
            'aria-label="Gambar soal" fill="none" stroke="#3b5bdb" stroke-width="3" '
            'stroke-linejoin="round" stroke-linecap="round">' + isi + '</svg>')


def teks_svg(x, y, isi, ukuran=13, tebal=True, warna="#1d2440", jangkar="middle"):
    """Buat elemen ``<text>`` SVG dengan gaya standar."""
    bobot = ' font-weight="bold"' if tebal else ""
    return (f'<text x="{x}" y="{y}" font-size="{ukuran}" font-family="sans-serif"{bobot} '
            f'text-anchor="{jangkar}" fill="{warna}" stroke="none">{isi}</text>')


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


def buat_paket(kode_topik, pembangkit, gabungan, topik, jumlah=JUMLAH_SOAL, rng=None):
    """Buat ``jumlah`` soal berbeda untuk satu topik atau satu paket gabungan."""
    if topik not in kode_topik:
        raise ValueError(f"topik tidak dikenal: {topik}")
    r = rng or random.Random()
    if topik in gabungan:
        return rakit({k: pembangkit[k] for k in gabungan[topik]}, topik, topik, jumlah, r)
    return rakit(pembangkit, topik, None, jumlah, r)
