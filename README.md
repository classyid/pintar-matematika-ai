# ⭐ Bintang Kelas

Repositori ini berisi dua program belajar matematika:

1. **Bintang Kelas** — aplikasi web latihan soal SD: Matematika, Bahasa Inggris, IPAS, dan Bahasa Sunda (di bawah ini).
2. **Math Guru AI** — asisten tanya-jawab matematika di terminal ([lihat di bawah](#-math-guru-ai)).

## Aplikasi Latihan Soal SD

- Empat mata pelajaran dalam satu aplikasi: **Matematika**, **Bahasa Inggris**, dan **IPAS** (kelas 4),
  serta **Bahasa Sunda** (kelas 1)
- 20 soal pilihan ganda yang selalu baru setiap kali latihan
- Matematika — 12 pilihan topik: penjumlahan & pengurangan, perkalian, pembagian, pecahan, KPK & FPB,
  nilai tempat & pembulatan, keliling & luas, bangun datar, pengukuran (subtopik panjang, berat, volume, waktu, dan
  kuantitas bisa dipilih satu atau beberapa), soal cerita, campuran, dan paket Latihan Asesmen (pecahan, bangun datar,
  pengukuran panjang & berat)
- Bahasa Inggris — mengikuti buku Kemendikbudristek *My Next Words Grade 4*: satu topik per unit
  (Unit 1–7 semester 1, Unit 8–12 semester 2), ditambah Semester 1 Review, Semester 2 Review, dan
  paket Latihan Tes Sumatif 3 sesuai kisi-kisi sekolah (soal berbahasa Inggris, pembahasan
  berbahasa Indonesia)
- IPAS kelas 4 — sesuai kisi-kisi Sumatif 2: Bab 2 (peta, jenis peta, letak astronomis dan geografis,
  pemerintahan daerah) dan Bab 4 (gaya, macam-macam gaya, manfaat gaya, gaya gesek), ditambah gabungan per bab
  dan Latihan Sumatif 2
- Bahasa Sunda kelas 1 — mengikuti buku Dinas Pendidikan Provinsi Jawa Barat *Pamekar Diajar Basa
  Sunda*: satu topik per pangajaran (1–4 semester 1, 5–8 semester 2), ditambah gabungan tiap semester
- Nilai langsung dihitung, lengkap dengan pembahasan tiap soal
- Semua hasil latihan tercatat dan bisa dilihat di halaman Riwayat

### Menjalankan

Hanya butuh Python 3.9+ — tidak ada yang perlu di-`pip install`.

```bash
python3 app.py
```

Lalu buka <http://localhost:8000> di browser.

| Pilihan | Kegunaan |
|---|---|
| `--port 9000` | memakai port lain |
| `--host 0.0.0.0` | agar bisa dibuka dari HP/komputer lain di jaringan yang sama |
| `--db lokasi/berkas.db` | lokasi penyimpanan hasil latihan (bawaan: `data/latihan.db`) |

### Deploy

Versi daring berjalan di <https://bintangkelas.cronosstudio.id> dan diperbarui otomatis oleh
GitHub Actions setiap kali ada perubahan di cabang `main`. Cara menyiapkan server, secret, dan
penanganan masalahnya ada di [deploy/README.md](deploy/README.md).

### Uji otomatis

```bash
python3 -m unittest discover -s tests
```

Rancangan lengkap (layar, API, model data) ada di [docs/DESAIN.md](docs/DESAIN.md).

---

# 🎯 Math Guru AI

Asisten pembelajaran matematika pintar yang ditenagai oleh Google Gemini AI. Dirancang untuk membantu siswa memahami konsep matematika dengan cara yang interaktif dan menyenangkan.

## ✨ Fitur Utama
- 🤖 Berbasis Google Gemini AI (upgrade dari Ollama + Qwen)
- 🎓 Penjelasan step-by-step yang mudah dipahami
- 📝 Contoh soal yang relevan
- 💡 Pendekatan pembelajaran yang adaptif
- 🌐 Dukungan Bahasa Indonesia
- ⚡ Respons cepat dan akurat
- 🔄 Fitur retry otomatis untuk koneksi yang stabil
- 🧹 Fitur clear screen untuk antarmuka yang bersih

## 🚀 Perbandingan dengan Versi Sebelumnya

Sebelumnya:
- Menggunakan Ollama + Qwen
- Memerlukan server lokal
- Setup yang lebih kompleks

Sekarang:
- Menggunakan Google Gemini
- Cloud-based, tanpa perlu server lokal
- Setup lebih sederhana
- Performa lebih stabil

## 🛠️ Cara Menggunakan

### Prasyarat
```bash
pip install google-genai tenacity
```

### Konfigurasi
1. Dapatkan API key dari [Google AI Studio](https://aistudio.google.com/apikey)
2. Simpan API key di variabel lingkungan `GEMINI_API_KEY` (jangan menulis API key langsung di dalam kode):
```bash
# Linux / macOS
export GEMINI_API_KEY="AIza..."

# Windows PowerShell
$env:GEMINI_API_KEY = "AIza..."
```
Opsional: ganti model bawaan (`gemini-2.5-flash`) lewat variabel lingkungan `GEMINI_MODEL`.

### Menjalankan Aplikasi
1. Download atau clone repository ini
```bash
git clone https://github.com/hidayat365/pintar-matematika.git
cd pintar-matematika
```

2. Jalankan aplikasi
```bash
python3 math_guru.py
```

## 📖 Penggunaan

Setelah aplikasi berjalan:
1. Ketik pertanyaan matematika Anda dalam Bahasa Indonesia
2. Tunggu respons dari AI
3. Gunakan perintah khusus:
   - Ketik `clear` untuk membersihkan layar
   - Ketik `keluar` untuk mengakhiri sesi

## 🤝 Kontribusi

Kontribusi selalu diterima! Cara berkontribusi:
1. Fork repository ini
2. Buat branch baru (`git checkout -b fitur-baru`)
3. Commit perubahan Anda (`git commit -m 'Menambahkan fitur baru'`)
4. Push ke branch tersebut (`git push origin fitur-baru`)
5. Buat Pull Request

## 📝 Lisensi

Proyek ini dilisensikan di bawah MIT License.

## 🙏 Kredit

- [Google Gen AI SDK](https://ai.google.dev/)
- [Tenacity](https://tenacity.readthedocs.io/)

## 📞 Dukungan

Jika Anda menemukan masalah atau memiliki pertanyaan:
1. Buat issue di repository ini
2. Hubungi kami melalui email di: kontak@classy.id
```
