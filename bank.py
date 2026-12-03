"""Daftar mata pelajaran dan topiknya; pintu tunggal bagi app.py untuk membuat soal."""

import soal
import soal_inggris
import soal_ipas
import soal_sunda

JUMLAH_SOAL = soal.JUMLAH_SOAL

_MAPEL = [
    {"kode": "matematika", "nama": "Matematika", "kelas": "Kelas 4", "ikon": "🧮", "modul": soal},
    {"kode": "inggris", "nama": "Bahasa Inggris", "kelas": "Kelas 4", "ikon": "📘", "modul": soal_inggris},
    {"kode": "ipas", "nama": "IPAS", "kelas": "Kelas 4", "ikon": "🔬", "modul": soal_ipas},
    {"kode": "sunda", "nama": "Bahasa Sunda", "kelas": "Kelas 1", "ikon": "🎋", "modul": soal_sunda},
]

# Untuk dikirim ke browser.
MAPEL = [{"kode": m["kode"], "nama": m["nama"], "kelas": m["kelas"], "ikon": m["ikon"],
          "topik": m["modul"].TOPIK}
         for m in _MAPEL]

_INDEKS = {t["kode"]: (m, t) for m in _MAPEL for t in m["modul"].TOPIK}
KODE_TOPIK = list(_INDEKS)


def daftar_subtopik(kode):
    """Subtopik yang bisa dipilih untuk sebuah topik (kosong bila tidak ada)."""
    return _INDEKS[kode][1].get("subtopik", []) if kode in _INDEKS else []


def periksa_subtopik(kode, subtopik):
    """Rapikan pilihan subtopik. Hasilnya daftar kode urut seperti di definisi topik, atau None
    bila topik tidak punya subtopik. Tanpa pilihan berarti semua subtopik. ValueError bila tidak sah."""
    semua = [s["kode"] for s in daftar_subtopik(kode)]
    if not semua:
        if subtopik:
            raise ValueError("Topik ini tidak memiliki subtopik.")
        return None
    if subtopik is None:
        return semua
    if not isinstance(subtopik, list) or not all(isinstance(s, str) for s in subtopik):
        raise ValueError("Subtopik harus berupa daftar kode subtopik.")
    if not subtopik:
        raise ValueError("Pilih minimal satu subtopik.")
    asing = [s for s in subtopik if s not in semua]
    if asing:
        raise ValueError(f"Subtopik tidak dikenal: {', '.join(asing)}.")
    return [s for s in semua if s in subtopik]


def nama_topik(kode, subtopik=None):
    """Nama topik; bila hanya sebagian subtopik yang dipilih, nama subtopiknya ikut disebut."""
    if kode not in _INDEKS:
        return kode
    nama = _INDEKS[kode][1]["nama"]
    semua = daftar_subtopik(kode)
    if subtopik and len(subtopik) < len(semua):
        nama += " (" + ", ".join(s["nama"] for s in semua if s["kode"] in subtopik) + ")"
    return nama


def nama_mapel(kode):
    return _INDEKS[kode][0]["nama"] if kode in _INDEKS else ""


def buat_latihan(topik, rng=None, subtopik=None):
    if topik not in _INDEKS:
        raise ValueError(f"topik tidak dikenal: {topik}")
    modul = _INDEKS[topik][0]["modul"]
    if subtopik:
        return modul.buat_latihan(topik, rng=rng, subtopik=subtopik)
    return modul.buat_latihan(topik, rng=rng)
