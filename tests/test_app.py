import json
import random
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app  # noqa: E402
import bank  # noqa: E402
from soal import (  # noqa: E402
    inggris as soal_inggris,
    ipas as soal_ipas,
    matematika as soal,
    sunda as soal_sunda,
    umum as soal_umum,
)


class UjiSoalUmum(unittest.TestCase):
    def test_alat_bantu_bersama(self):
        from xml.dom.minidom import parseString
        self.assertEqual(soal_umum.fmt(12500), "12.500")
        self.assertEqual(soal_umum.JUMLAH_SOAL, 20)
        g = soal_umum.svg(soal_umum.teks_svg(10, 20, "Uji", 12))
        parseString(g)
        s = soal_umum.tandai_kunci({"teks": "t"}, "k1", 2)
        self.assertEqual(s["kunci"], ("k1", 2))
        butir = soal_umum.dari_butir([("Apa?", "A", ["B", "C", "D"], "Karena A.")])
        hasil = butir(random.Random(1))
        self.assertEqual(hasil["pilihan"][hasil["benar"]], "A")
        self.assertEqual(len(set(hasil["pilihan"])), 4)

    def test_math_guru_sintaks_dan_konfigurasi(self):
        import ast
        sumber = (Path(__file__).resolve().parent.parent / "math_guru.py").read_text(encoding="utf-8")
        pohon = ast.parse(sumber)
        impor = {
            alias.name
            for node in ast.walk(pohon)
            if isinstance(node, ast.Import)
            for alias in node.names
        } | {
            node.module
            for node in ast.walk(pohon)
            if isinstance(node, ast.ImportFrom) and node.module
        }
        self.assertNotIn("google.generativeai", impor)
        self.assertNotIn("langchain_core.messages", impor)
        self.assertIn("google", impor)
        self.assertIn("GEMINI_API_KEY", sumber)
        self.assertNotIn("<apikey-Gemini>", sumber)


class UjiSoal(unittest.TestCase):
    def test_setiap_topik_menghasilkan_20_soal_unik_dan_sah(self):
        for kode in soal.KODE_TOPIK:
            for benih in range(150):
                daftar = soal.buat_latihan(kode, rng=random.Random(benih))
                self.assertEqual(len(daftar), 20, kode)
                self.assertEqual(len({(s["teks"], s.get("gambar")) for s in daftar}), 20, kode)
                for s in daftar:
                    self.assertEqual(len(s["pilihan"]), 4, s)
                    self.assertEqual(len(set(s["pilihan"])), 4, s)
                    self.assertIn(s["benar"], range(4), s)
                    self.assertTrue(s["pembahasan"], s)
                    self.assertNotIn("kunci", s)

    def test_setiap_pembangkit_berjalan(self):
        r = random.Random(7)
        for kode, daftar in soal.PEMBANGKIT.items():
            for buat in daftar:
                for _ in range(300):
                    s = buat(r)
                    self.assertEqual(len(set(s["pilihan"])), 4, (buat.__name__, s))

    def test_soal_bergambar_sah_dan_tidak_berulang(self):
        from xml.dom.minidom import parseString
        ada = 0
        for benih in range(60):
            daftar = soal.buat_latihan("bangun-datar", rng=random.Random(benih))
            gambar = [s["gambar"] for s in daftar if "gambar" in s]
            ada += len(gambar)
            self.assertEqual(len(gambar), len(set(gambar)))
            for g in gambar:
                parseString(g)                      # SVG harus XML yang sah
            self.assertTrue(all("kunci" not in s for s in daftar))
        self.assertGreater(ada, 0)

    def test_bangun_datar_mencakup_semua_subtopik(self):
        nama = {f.__name__ for f in soal.PEMBANGKIT["bangun-datar"]}
        for wajib in ("bd_kurva_gambar", "bd_segi_banyak_gambar", "bd_segi_banyak_teori",
                      "bd_jenis_segitiga", "bd_segiempat_gambar", "bd_dekomposisi_segitiga",
                      "bd_komposisi_persegi", "bd_susun_gambar"):
            self.assertIn(wajib, nama)

    def test_pengukuran_per_subtopik(self):
        import itertools
        import re
        kata = {"panjang": r"\b(km|hm|dam|dm|cm|mm|meteran)\b",
                "berat": r"\b(kg|gram|ons|dag|ton|kuintal|pon|timbangan)\b",
                "volume": r"\b(liter|ml|kl|hl|dal|dl|cl|cc)\b",
                "waktu": r"\b(menit|detik|jam|hari|minggu|bulan|tahun|abad|windu|dasawarsa|pukul)\b",
                "kuantitas": r"\b(lusin|kodi|rim|gros|lembar)\b"}
        semua = [s["kode"] for s in soal.SUBTOPIK_UKUR]
        self.assertEqual(semua, list(kata))
        for kode in semua:                       # satu subtopik: tidak ada satuan subtopik lain
            lain = "|".join(kata[k] for k in semua if k != kode)
            for benih in range(40):
                for s in soal.buat_latihan("pengukuran", rng=random.Random(benih), subtopik=[kode]):
                    # Pengecoh boleh memakai satuan lain (mis. "gram" untuk soal jarak); soal dan
                    # jawaban benarnya tidak.
                    isi = " ".join([s["teks"], str(s["pilihan"][s["benar"]])])
                    self.assertIsNone(re.search(lain, isi), (kode, isi))
        for n in range(1, len(semua) + 1):       # semua kombinasi: 20 soal unik dan sah
            for kombo in itertools.combinations(semua, n):
                for benih in range(15):
                    daftar = soal.buat_latihan("pengukuran", rng=random.Random(benih), subtopik=list(kombo))
                    self.assertEqual(len({s["teks"] for s in daftar}), 20)
                    for s in daftar:
                        self.assertEqual(len(set(s["pilihan"])), 4, s)
        with self.assertRaises(ValueError):
            soal.buat_latihan("pengukuran", subtopik=["suhu"])
        with self.assertRaises(ValueError):
            soal.buat_latihan("perkalian", subtopik=["panjang"])

    def test_latihan_berikutnya_berbeda(self):
        a = [s["teks"] for s in soal.buat_latihan("perkalian")]
        b = [s["teks"] for s in soal.buat_latihan("perkalian")]
        self.assertNotEqual(a, b)

    def test_kunci_hitungan_benar(self):
        r = random.Random(1)
        for _ in range(200):
            s = soal.kali_1(r)
            a, b = s["teks"].replace(" = …", "").split(" × ")
            self.assertEqual(s["pilihan"][s["benar"]], str(int(a) * int(b)))

    def test_campuran_memuat_semua_topik(self):
        daftar = soal.buat_latihan("campuran", rng=random.Random(3))
        self.assertEqual(len(daftar), 20)

    def test_asesmen_pembangkit_dan_kunci(self):
        r = random.Random(13)
        for daftar in soal.PEMBANGKIT_ASESMEN.values():
            for buat in daftar:
                for _ in range(200):
                    s = buat(r)
                    self.assertEqual(len(set(s["pilihan"])), 4, (buat.__name__, s))
                    self.assertIn(s["benar"], range(4), (buat.__name__, s))
                    self.assertTrue(s["pembahasan"], (buat.__name__, s))
        # Verifikasi kebenaran tanda perbandingan pecahan.
        for _ in range(200):
            s = soal.pc_tanda(r)
            bagian = s["teks"].split("pada ")[1].split(" adalah")[0]
            kiri, kanan = bagian.split(" … ")
            a, b = map(int, kiri.split("/"))
            c, d = map(int, kanan.split("/"))
            harap = "<" if a * d < c * b else ">" if a * d > c * b else "="
            self.assertEqual(s["pilihan"][s["benar"]], harap, s["teks"])
        # Verifikasi kebenaran urutan pecahan.
        for _ in range(200):
            s = soal.pc_urut(r)
            nilai = [int(p.split("/")[0]) / int(p.split("/")[1])
                     for p in s["pilihan"][s["benar"]].split(", ")]
            if "terkecil hingga terbesar" in s["teks"]:
                self.assertEqual(nilai, sorted(nilai), s)
            else:
                self.assertEqual(nilai, sorted(nilai, reverse=True), s)
        # Verifikasi pecahan senilai yang dipilih benar-benar senilai.
        for _ in range(200):
            s = soal.pc_senilai_pilih(r)
            asal = s["teks"].split("dengan ")[1].split(" adalah")[0]
            a, b = map(int, asal.split("/"))
            c, d = map(int, s["pilihan"][s["benar"]].split("/"))
            self.assertEqual(a * d, b * c, s)
            for i, p in enumerate(s["pilihan"]):
                if i != s["benar"]:
                    x, y = map(int, p.split("/"))
                    self.assertNotEqual(a * y, b * x, s)
        # Verifikasi konversi desimal/persen dan penguraian cm -> m cm.
        for _ in range(200):
            s = soal.uk_urai_panjang(r)
            total = int([t for t in s["teks"].split() if t.isdigit()][0])
            jawab = s["pilihan"][s["benar"]]
            self.assertEqual(jawab, f"{total // 100} m {total % 100} cm", s)
        with self.assertRaises(ValueError):
            soal.buat_latihan("asesmen", subtopik=["panjang"])


class UjiSoalInggris(unittest.TestCase):
    def test_topik_mengikuti_unit_buku(self):
        kode = soal_inggris.KODE_TOPIK
        self.assertEqual(kode[:12], [f"en-unit-{i}" for i in range(1, 13)])
        self.assertEqual(kode[12:], ["en-semester-1", "en-semester-2", "en-ts3"])
        for t in soal_inggris.TOPIK[:7]:
            self.assertEqual(t["kelompok"], "Semester 1")
        for t in soal_inggris.TOPIK[7:12]:
            self.assertEqual(t["kelompok"], "Semester 2")

    def test_setiap_topik_menghasilkan_20_soal_unik_dan_sah(self):
        from xml.dom.minidom import parseString
        for kode in soal_inggris.KODE_TOPIK:
            for benih in range(150):
                daftar = soal_inggris.buat_latihan(kode, rng=random.Random(benih))
                self.assertEqual(len(daftar), 20, kode)
                kunci = {(s["teks"], s.get("bacaan"), s.get("gambar"), tuple(sorted(map(str, s["pilihan"]))))
                         for s in daftar}
                self.assertEqual(len(kunci), 20, kode)
                for s in daftar:
                    self.assertEqual(len(set(s["pilihan"])), 4, s)
                    self.assertIn(s["benar"], range(4), s)
                    self.assertTrue(s["pembahasan"], s)
                    self.assertNotIn("kunci", s)
                    if "gambar" in s and benih < 10:
                        parseString(s["gambar"])

    def test_setiap_pembangkit_berjalan(self):
        r = random.Random(7)
        for daftar in soal_inggris.PEMBANGKIT.values():
            for buat in set(daftar):
                for _ in range(300):
                    s = buat(r)
                    self.assertEqual(len(set(map(str, s["pilihan"]))), 4, (buat.__name__, s))

    def test_kata_bilangan_dan_jam(self):
        contoh = {7: "seven", 13: "thirteen", 40: "forty", 58: "fifty-eight", 100: "one hundred"}
        for n, kata in contoh.items():
            self.assertEqual(soal_inggris.kata_bilangan(n), kata)
        jam = {(7, 0): "seven o'clock", (8, 30): "half past eight", (3, 15): "quarter past three",
               (6, 45): "quarter to seven", (12, 45): "quarter to one"}
        for (j, m), kata in jam.items():
            self.assertEqual(soal_inggris._ucapan_jam(j, m), kata)

    def test_kunci_tata_bahasa(self):
        r = random.Random(5)
        jamak = ("I", "You", "We", "They", "Aisyah and Cici", "Joshua and Made", "The students")
        for _ in range(300):
            s = soal_inggris.u4_negatif(r)
            subjek = s["teks"].split(" ___")[0]
            self.assertEqual(s["pilihan"][s["benar"]], "don't" if subjek in jamak else "doesn't", s["teks"])
            s = soal_inggris.u5_there(r)
            tunggal = s["teks"].split("___ ")[1].split()[0] in ("a", "an")
            self.assertEqual(s["pilihan"][s["benar"]], "is" if tunggal else "are", s["teks"])

    def test_kosakata_kisi_kisi_tercakup(self):
        semua = {**soal_inggris.BENDA_5, **soal_inggris.BENDA_6}
        for kata in ("mirror", "soap", "toothbrush", "sink", "sofa", "stool", "carpet", "side table", "pan",
                     "frying pan", "stove", "cooking oil", "spice container", "cabinet", "trash bin", "bed",
                     "pillow", "bolster", "blanket", "desk", "bookshelf", "desk lamp", "wardrobe", "turner",
                     "bowl", "chopping board", "grater", "kettle", "spoon", "knife", "oven", "peeler",
                     "plate", "pot", "painting", "lamp", "chair", "table", "shampoo", "toilet paper"):
            self.assertTrue(kata in semua or kata == "sofa", kata)
        for kata in ("serve", "cook", "grate", "cut", "boil", "simmer", "turn", "check", "taste", "peel",
                     "add", "mix", "fry", "clean"):
            self.assertIn(kata, soal_inggris.MEMASAK)

    def test_bacaan_dikelompokkan(self):
        for benih in range(40):
            daftar = soal_inggris.buat_latihan("en-unit-10", rng=random.Random(benih))
            urutan = [s["bacaan"] for s in daftar if "bacaan" in s]
            self.assertEqual(len(set(urutan)), len([1 for i, b in enumerate(urutan) if i == 0 or b != urutan[i - 1]]))

    def test_topik_kedua_mapel_tidak_bertabrakan(self):
        self.assertEqual(len(bank.KODE_TOPIK), len(set(bank.KODE_TOPIK)))
        self.assertEqual(bank.nama_mapel("en-unit-3"), "Bahasa Inggris")
        self.assertEqual(bank.nama_mapel("pecahan"), "Matematika")


class UjiSoalIpas(unittest.TestCase):
    def test_topik_sesuai_kisi_kisi(self):
        self.assertEqual(soal_ipas.KODE_TOPIK, [
            "ipas-peta", "ipas-jenis-peta", "ipas-letak", "ipas-pemda", "ipas-gaya", "ipas-macam-gaya",
            "ipas-manfaat-gaya", "ipas-gaya-gesek", "ipas-bab-2", "ipas-bab-4", "ipas-sumatif-2"])
        self.assertEqual(bank.nama_mapel("ipas-letak"), "IPAS")
        self.assertEqual(set(soal_ipas.GABUNGAN["ipas-sumatif-2"]), set(soal_ipas.PEMBANGKIT))

    def test_setiap_topik_menghasilkan_20_soal_unik_dan_sah(self):
        from xml.dom.minidom import parseString
        for kode in soal_ipas.KODE_TOPIK:
            for benih in range(150):
                daftar = soal_ipas.buat_latihan(kode, rng=random.Random(benih))
                self.assertEqual(len(daftar), 20, kode)
                kunci = {(s["teks"], s.get("bacaan"), s.get("gambar"), tuple(sorted(s["pilihan"]))) for s in daftar}
                self.assertEqual(len(kunci), 20, kode)
                for s in daftar:
                    self.assertEqual(len(set(s["pilihan"])), 4, s)
                    self.assertIn(s["benar"], range(4), s)
                    self.assertTrue(s["pembahasan"], s)
                    self.assertNotIn("kunci", s)
                    if "gambar" in s and benih < 10:
                        parseString(s["gambar"])

    def test_setiap_pembangkit_berjalan(self):
        r = random.Random(7)
        for daftar in soal_ipas.PEMBANGKIT.values():
            for buat in daftar:
                for _ in range(300):
                    s = buat(r)
                    self.assertEqual(len(set(map(str, s["pilihan"]))), 4, s)

    def test_butir_tetap_tidak_memuat_jawaban_di_pengecoh(self):
        for daftar in (soal_ipas._PETA, soal_ipas._JENIS, soal_ipas._LETAK, soal_ipas._PEMDA, soal_ipas._GAYA,
                       soal_ipas._MACAM, soal_ipas._MANFAAT, soal_ipas._GESEK):
            for teks, jawab, salah, bahas in daftar:
                self.assertGreaterEqual(len(set(salah)), 3, teks)
                self.assertNotIn(jawab, salah, teks)
                self.assertTrue(bahas, teks)

    def test_arah_kota_sesuai_posisi(self):
        r = random.Random(11)
        for _ in range(300):
            s = soal_ipas.p_arah_kota(r)
            _, a, b, c, d = s["kunci"]
            dx, dy = a - c, d - b
            arah = ("utara" if dy > 0 else "selatan" if dy < 0 else "")
            arah2 = ("timur" if dx > 0 else "barat" if dx < 0 else "")
            if arah and arah2:
                harap = {"utaratimur": "timur laut", "utarabarat": "barat laut",
                         "selatantimur": "tenggara", "selatanbarat": "barat daya"}[arah + arah2]
            else:
                harap = arah or arah2
            self.assertEqual(s["pilihan"][s["benar"]], harap)

    def test_skala_dan_garis_lintang(self):
        r = random.Random(4)
        for _ in range(200):
            s = soal_ipas.p_skala_hitung(r)
            skala = int(s["teks"].split("1 : ")[1].split(",")[0].replace(".", ""))
            cm = int(s["teks"].split("adalah ")[1].split(" cm")[0])
            self.assertEqual(s["pilihan"][s["benar"]], f"{cm * skala // 100_000} km")
        self.assertEqual(soal_ipas._lintang(4), "4° LU")
        self.assertEqual(soal_ipas._lintang(-6), "6° LS")
        self.assertEqual(soal_ipas._lintang(0), "0°")

    def test_pengecoh_gaya_tidak_ambigu(self):
        r = random.Random(8)
        for _ in range(500):
            s = soal_ipas.p_jenis_gaya(r)
            jawab = s["pilihan"][s["benar"]]
            if jawab in ("gaya listrik", "gaya pegas", "gaya gravitasi", "gaya gesek"):
                self.assertNotIn("gaya otot", s["pilihan"], s["teks"])


class UjiSoalSunda(unittest.TestCase):
    def test_topik_mengikuti_pangajaran_buku(self):
        kode = soal_sunda.KODE_TOPIK
        self.assertEqual(kode[:8], [f"su-pangajaran-{i}" for i in range(1, 9)])
        self.assertEqual(kode[8:], ["su-semester-1", "su-semester-2"])
        self.assertEqual({t["kelompok"] for t in soal_sunda.TOPIK[:4]}, {"Semester 1"})
        self.assertEqual({t["kelompok"] for t in soal_sunda.TOPIK[4:8]}, {"Semester 2"})
        self.assertEqual(bank.nama_mapel("su-pangajaran-1"), "Bahasa Sunda")

    def test_setiap_topik_menghasilkan_20_soal_unik_dan_sah(self):
        for kode in soal_sunda.KODE_TOPIK:
            for benih in range(150):
                daftar = soal_sunda.buat_latihan(kode, rng=random.Random(benih))
                self.assertEqual(len(daftar), 20, kode)
                self.assertEqual(len({(s["teks"], s.get("bacaan")) for s in daftar}), 20, kode)
                for s in daftar:
                    self.assertEqual(len(set(s["pilihan"])), 4, s)
                    self.assertIn(s["benar"], range(4), s)
                    self.assertTrue(s["pembahasan"], s)
                    self.assertNotIn("kunci", s)

    def test_setiap_pembangkit_berjalan(self):
        r = random.Random(7)
        for daftar in soal_sunda.PEMBANGKIT.values():
            for buat in daftar:
                for _ in range(300):
                    s = buat(r)
                    self.assertEqual(len(set(s["pilihan"])), 4, s)

    def test_jawaban_bacaan_ada_di_dalam_bacaan(self):
        semua = [b for n in range(1, 9) for b in getattr(soal_sunda, f"_BACAAN_{n}", [])]
        self.assertGreater(len(semua), 30)
        for bacaan, butir in semua:
            for teks, jawab, salah, *_ in butir:
                self.assertEqual(len(set(salah)), len(salah), teks)
                self.assertNotIn(jawab, salah, teks)
                self.assertGreaterEqual(len(salah), 3, teks)

    def test_pemenggalan_suku_kata(self):
        for n in (1, 2, 3, 4, 6):
            for ejaan in getattr(soal_sunda, f"_EJAAN_{n}"):
                salah = soal_sunda._geser(ejaan)[:3]
                self.assertEqual(len(set(salah)), 3, ejaan)
                self.assertNotIn(ejaan, salah)
                for s in salah:
                    self.assertEqual(s.replace("-", ""), ejaan.replace("-", ""))

    def test_susun_kalimat_memakai_kata_yang_sama(self):
        r = random.Random(3)
        for daftar in (soal_sunda._SUSUN_5, soal_sunda._SUSUN_7, soal_sunda._SUSUN_8):
            for acak, benar in daftar:
                self.assertEqual(sorted(acak.lower().split(" – ")), sorted(benar.lower().split()), benar)
            for _ in range(100):
                s = soal_sunda._susun(daftar)(r)
                kata = [sorted(p.lower().rstrip(".").split()) for p in s["pilihan"]]
                self.assertTrue(all(k == kata[0] for k in kata), s)


class UjiApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db = Path(cls.tmp.name) / "uji.db"
        cls.server = app.buat_server("127.0.0.1", 0, cls.db, senyap=True)
        cls.alamat = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def minta(self, jalur, data=None):
        badan = json.dumps(data).encode() if data is not None else None
        req = urllib.request.Request(self.alamat + jalur, data=badan,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as res:
                return res.status, json.loads(res.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def kunci(self, id_latihan):
        db = app.buka_db(self.db)
        try:
            baris = db.execute("SELECT soal FROM latihan WHERE id = ?", (id_latihan,)).fetchone()
        finally:
            db.close()
        return [s["benar"] for s in json.loads(baris["soal"])]

    def test_halaman_utama(self):
        with urllib.request.urlopen(self.alamat + "/") as res:
            halaman = res.read()
        self.assertIn(b"<title>Bintang Kelas", halaman)
        self.assertIn(b'href="/favicon.svg"', halaman)
        self.assertNotIn(b"Pintar Matematika", halaman)
        for jalur, jenis, awal in (("/favicon.svg", "image/svg+xml", b"<svg"),
                                   ("/favicon.ico", "image/x-icon", b"\x00\x00\x01\x00"),
                                   ("/apple-touch-icon.png", "image/png", b"\x89PNG")):
            with urllib.request.urlopen(self.alamat + jalur) as res:
                self.assertEqual(res.headers["Content-Type"], jenis)
                self.assertTrue(res.read().startswith(awal), jalur)

    def test_alur_lengkap(self):
        status, topik = self.minta("/api/topik")
        self.assertEqual(status, 200)
        self.assertEqual([m["kode"] for m in topik["mapel"]], ["matematika", "inggris", "ipas", "sunda"])
        self.assertEqual([len(m["topik"]) for m in topik["mapel"]], [12, 15, 11, 10])

        status, latihan = self.minta("/api/latihan", {"nama": "Budi", "topik": "pecahan"})
        self.assertEqual(status, 200)
        self.assertEqual(len(latihan["soal"]), 20)
        self.assertNotIn("benar", latihan["soal"][0])       # kunci tidak bocor
        self.assertNotIn("pembahasan", latihan["soal"][0])

        status, jalan = self.minta(f"/api/latihan/{latihan['id']}")
        self.assertNotIn("benar", jalan["soal"][0])

        kunci = self.kunci(latihan["id"])
        jawaban = list(kunci)
        jawaban[0] = (kunci[0] + 1) % 4   # satu salah
        jawaban[1] = None                 # satu kosong
        status, hasil = self.minta(f"/api/latihan/{latihan['id']}/jawab", {"jawaban": jawaban})
        self.assertEqual(status, 200)
        self.assertEqual(hasil["benar"], 18)
        self.assertEqual(hasil["nilai"], 90)
        self.assertEqual(hasil["soal"][0]["benar"], kunci[0])

        status, _ = self.minta(f"/api/latihan/{latihan['id']}/jawab", {"jawaban": kunci})
        self.assertEqual(status, 409)                       # tidak bisa dikumpulkan ulang

        status, catatan = self.minta("/api/riwayat")
        self.assertIn(latihan["id"], [x["id"] for x in catatan["latihan"]])
        self.assertGreaterEqual(catatan["ringkasan"]["jumlah"], 1)

    def test_latihan_bahasa_inggris(self):
        status, latihan = self.minta("/api/latihan", {"nama": "Rina", "topik": "en-unit-10"})
        self.assertEqual(status, 200)
        self.assertEqual(latihan["mapel"], "Bahasa Inggris")
        self.assertTrue(any("bacaan" in s for s in latihan["soal"]))
        self.assertNotIn("benar", latihan["soal"][0])
        kunci = self.kunci(latihan["id"])
        status, hasil = self.minta(f"/api/latihan/{latihan['id']}/jawab", {"jawaban": kunci})
        self.assertEqual((status, hasil["nilai"]), (200, 100))
        _, catatan = self.minta("/api/riwayat")
        baris = next(x for x in catatan["latihan"] if x["id"] == latihan["id"])
        self.assertEqual((baris["mapel"], baris["nama_topik"]), ("Bahasa Inggris", "Unit 10 · He Always Gets Up at 5 O'clock"))

    def test_batalkan_latihan(self):
        _, latihan = self.minta("/api/latihan", {"nama": "Budi", "topik": "perkalian"})
        status, hasil = self.minta(f"/api/latihan/{latihan['id']}/batal", {})
        self.assertEqual((status, hasil["dibatalkan"]), (200, True))
        # sudah terhapus: tidak bisa dibuka, dikumpulkan, atau dibatalkan lagi, dan tidak masuk riwayat
        self.assertEqual(self.minta(f"/api/latihan/{latihan['id']}")[0], 404)
        self.assertEqual(self.minta(f"/api/latihan/{latihan['id']}/jawab", {"jawaban": [0] * 20})[0], 404)
        self.assertEqual(self.minta(f"/api/latihan/{latihan['id']}/batal", {})[0], 404)
        _, catatan = self.minta("/api/riwayat")
        self.assertNotIn(latihan["id"], [x["id"] for x in catatan["latihan"]])

    def test_latihan_selesai_tidak_bisa_dibatalkan(self):
        _, latihan = self.minta("/api/latihan", {"nama": "Budi", "topik": "pembagian"})
        self.minta(f"/api/latihan/{latihan['id']}/jawab", {"jawaban": [None] * 20})
        self.assertEqual(self.minta(f"/api/latihan/{latihan['id']}/batal", {})[0], 409)
        _, catatan = self.minta("/api/riwayat")
        self.assertIn(latihan["id"], [x["id"] for x in catatan["latihan"]])

    def test_latihan_dengan_subtopik(self):
        status, latihan = self.minta("/api/latihan", {"nama": "Budi", "topik": "pengukuran",
                                                      "subtopik": ["waktu", "panjang", "waktu"]})
        self.assertEqual(status, 200)
        self.assertEqual(latihan["subtopik"], ["panjang", "waktu"])
        self.assertEqual(latihan["nama_topik"], "Pengukuran (Panjang, Waktu)")
        self.minta(f"/api/latihan/{latihan['id']}/jawab", {"jawaban": [None] * 20})
        _, catatan = self.minta("/api/riwayat")
        baris = next(x for x in catatan["latihan"] if x["id"] == latihan["id"])
        self.assertEqual((baris["nama_topik"], baris["subtopik"]), ("Pengukuran (Panjang, Waktu)", ["panjang", "waktu"]))
        # Tanpa pilihan, atau semua dipilih: semua subtopik dan nama topik polos.
        _, semua = self.minta("/api/latihan", {"nama": "Budi", "topik": "pengukuran"})
        self.assertEqual((semua["nama_topik"], len(semua["subtopik"])), ("Pengukuran", 5))
        _, biasa = self.minta("/api/latihan", {"nama": "Budi", "topik": "perkalian"})
        self.assertEqual((biasa["nama_topik"], biasa["subtopik"]), ("Perkalian", None))
        for salah, pesan in ((["suhu"], "Subtopik tidak dikenal: suhu."), ([], "Pilih minimal satu subtopik."),
                             ("panjang", "Subtopik harus berupa daftar kode subtopik.")):
            status, galat = self.minta("/api/latihan", {"nama": "Budi", "topik": "pengukuran", "subtopik": salah})
            self.assertEqual((status, galat["galat"]), (400, pesan))
        status, galat = self.minta("/api/latihan", {"nama": "Budi", "topik": "perkalian", "subtopik": ["panjang"]})
        self.assertEqual((status, galat["galat"]), (400, "Topik ini tidak memiliki subtopik."))
        status, topik = self.minta("/api/topik")
        ukur = next(t for t in topik["mapel"][0]["topik"] if t["kode"] == "pengukuran")
        self.assertEqual([s["kode"] for s in ukur["subtopik"]], ["panjang", "berat", "volume", "waktu", "kuantitas"])

    def test_database_lama_diperbarui(self):
        import sqlite3
        with tempfile.TemporaryDirectory() as tmp:
            lama = Path(tmp) / "lama.db"
            db = sqlite3.connect(lama)
            db.execute("CREATE TABLE latihan (id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT NOT NULL, "
                       "topik TEXT NOT NULL, dibuat TEXT NOT NULL, selesai TEXT, soal TEXT NOT NULL, "
                       "jawaban TEXT, benar INTEGER, nilai INTEGER, durasi INTEGER)")
            db.execute("INSERT INTO latihan (nama, topik, dibuat, selesai, soal, jawaban, benar, nilai, durasi) "
                       "VALUES ('Ani', 'pengukuran', '2026-11-01T08:00:00', '2026-11-01T08:10:00', '[]', '[]', 18, 90, 600)")
            db.commit()
            db.close()
            db = app.buka_db(lama)
            try:
                self.assertIn("subtopik", {b[1] for b in db.execute("PRAGMA table_info(latihan)")})
                catatan = app.riwayat(db)["latihan"]
                self.assertEqual([(c["nama"], c["nilai"], c["nama_topik"]) for c in catatan], [("Ani", 90, "Pengukuran")])
            finally:
                db.close()

    def test_masukan_tidak_sah(self):
        self.assertEqual(self.minta("/api/latihan", {"nama": "Budi", "topik": "kalkulus"})[0], 400)
        self.assertEqual(self.minta("/api/latihan/99999")[0], 404)
        for kosong in ("", "   ", None):                      # nama wajib diisi
            status, galat = self.minta("/api/latihan", {"nama": kosong, "topik": "campuran"})
            self.assertEqual((status, galat["galat"]), (400, "Nama harus diisi."))
        self.assertEqual(self.minta("/api/latihan", {"topik": "campuran"})[0], 400)
        _, latihan = self.minta("/api/latihan", {"nama": "  Budi   Santoso ", "topik": "campuran"})
        self.assertEqual(latihan["nama"], "Budi Santoso")
        self.assertEqual(self.minta(f"/api/latihan/{latihan['id']}/jawab", {"jawaban": [0]})[0], 400)
        self.assertEqual(self.minta(f"/api/latihan/{latihan['id']}/jawab", {"jawaban": [9] * 20})[0], 400)
        # latihan yang belum selesai tidak masuk riwayat
        _, catatan = self.minta("/api/riwayat")
        self.assertNotIn(latihan["id"], [x["id"] for x in catatan["latihan"]])
        self.assertEqual(self.minta("/../app.py")[0], 404)


if __name__ == "__main__":
    unittest.main()
