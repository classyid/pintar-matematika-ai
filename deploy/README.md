# Deploy ke bintangkelas.cronosstudio.id

Aplikasi berjalan di server Virtualmin (nginx) milik pengguna `cronosid`, dan diperbarui otomatis
oleh GitHub Actions setiap kali ada perubahan di cabang `main`.

```
Pengunjung ──https──▶ nginx (bintangkelas.cronosstudio.id) ──▶ 127.0.0.1:8765 ──▶ app.py
                                                                   layanan systemd "bintangkelas"
                                                                   berjalan sebagai cronosid

GitHub Actions: push ke main ─▶ uji otomatis ─▶ SSH (kunci khusus) ─▶ ~/bintangkelas/perbarui.sh
                                                                       └─ ambil kode, restart, cek
```

| Apa | Letak di server |
|---|---|
| Kode aplikasi | `/home/cronosid/bintangkelas/app` |
| Data latihan (SQLite) | `/home/cronosid/bintangkelas/data/latihan.db`, ikut tercadang oleh backup Virtualmin |
| Skrip pembaruan | `/home/cronosid/bintangkelas/perbarui.sh` |
| Layanan | `bintangkelas.service` dan `bintangkelas-muat-ulang.path` |
| Proxy nginx | blok bertanda `# bintangkelas-proxy` di konfigurasi nginx domain |

## Persiapan (sekali saja)

### 1. Domain dan DNS

Domain `bintangkelas.cronosstudio.id` sudah dibuat di Virtualmin (pemilik: `cronosid`) dan
DNS-nya (record A) mengarah ke `35.219.126.19`.

### 2. Buat kunci deploy di komputer Anda

Jalankan di komputer Anda sendiri (bukan di server):

```bash
ssh-keygen -t ed25519 -C bintangkelas-deploy -N "" -f bintangkelas-deploy
```

Hasilnya dua berkas:
- `bintangkelas-deploy`: kunci **rahasia**, nanti disimpan di GitHub. Jangan dibagikan.
- `bintangkelas-deploy.pub`: kunci **publik**, dipasang di server.

### 3. Pasang aplikasi di server

Masuk ke server sebagai root (lewat SSH, atau Webmin › Others › Text Login), lalu jalankan.
Ganti isi `KUNCI_DEPLOY` dengan isi berkas `bintangkelas-deploy.pub`. `KUNCI_DEPLOY="..."` harus
berada **di baris yang sama** dengan perintah `bash`. Kalau diketik di baris terpisah, skrip tidak
menerimanya.

```bash
curl -fsSL -o /root/pasang-bintangkelas.sh \
  https://raw.githubusercontent.com/hidayat365/pintar-matematika/main/deploy/pasang.sh
KUNCI_DEPLOY="ssh-ed25519 AAAA... bintangkelas-deploy" bash /root/pasang-bintangkelas.sh --nginx
```

Skrip ini:
1. mengambil kode dari GitHub ke `/home/cronosid/bintangkelas/app`;
2. menjalankan aplikasi sebagai layanan systemd di `127.0.0.1:8765` (sebagai `cronosid`, bukan root);
3. menambahkan reverse proxy ke konfigurasi nginx domain. Konfigurasi lama dicadangkan ke
   `/root/bintangkelas-cadangan`, diperiksa dengan `nginx -t`, dan otomatis dikembalikan bila gagal;
4. mendaftarkan kunci deploy. Kunci ini **hanya** bisa menjalankan `perbarui.sh`: tidak bisa membuka
   shell, menjalankan perintah lain, atau membuat terowongan port;
5. di akhir, selalu menampilkan isi semua secret GitHub, termasuk baris-baris `DEPLOY_KNOWN_HOSTS`
   (salin semuanya), serta apakah kunci deploy sudah terdaftar.

Skrip ini aman dijalankan ulang kapan saja. Untuk menampilkan ulang isi secret tanpa memasang apa pun:

```bash
bash /root/pasang-bintangkelas.sh --info
```

### 4. Sertifikat SSL

Di Virtualmin, pilih domain › **Server Configuration › SSL Certificate › Let's Encrypt** ›
*Request Certificate*. Lokasi `/.well-known/` tetap dilayani dari folder situs, sehingga sertifikat
bisa dibuat dan diperpanjang walaupun situsnya diteruskan ke aplikasi.

### 5. Isi secret di GitHub

Di repositori GitHub: **Settings › Secrets and variables › Actions › New repository secret**.

| Secret | Isi |
|---|---|
| `DEPLOY_HOST` | `35.219.126.19` |
| `DEPLOY_USER` | `cronosid` |
| `DEPLOY_SSH_KEY` | seluruh isi berkas `bintangkelas-deploy` (termasuk baris `-----BEGIN` dan `-----END`) |
| `DEPLOY_KNOWN_HOSTS` | baris-baris yang ditampilkan skrip pada langkah 3 (atau `--info`) |
| `DEPLOY_PORT` | *(opsional)* port SSH, bila bukan 22 |

Opsional, di tab **Variables**: `DEPLOY_URL` untuk alamat yang dicek setelah deploy (bawaan
`https://bintangkelas.cronosstudio.id`). Isi dengan `http://...` bila SSL belum aktif.

Setelah secret terisi, berkas kunci rahasia di komputer Anda boleh dihapus.

### 6. Jalankan deploy pertama

Buka tab **Actions** › *Deploy ke bintangkelas.cronosstudio.id* › **Run workflow**.
Selanjutnya deploy berjalan otomatis setiap kali ada merge ke `main`.

Selama secret belum diisi, deploy dilewati dengan peringatan, sedangkan uji otomatis tetap berjalan.

## Syarat server

- **SSH (port 22) bisa diakses dari internet.** GitHub Actions memakai alamat IP yang berubah-ubah.
  Di Google Cloud, aturan firewall bawaan `default-allow-ssh` sudah mengizinkannya.
- **Pengguna `cronosid` boleh login SSH.** Shell-nya tidak boleh `/bin/false` atau `nologin`.
  Aktifkan login SSH untuk pemilik domain di Virtualmin, atau sebagai root: `chsh -s /bin/bash cronosid`.
  Skrip pada langkah 3 memberi peringatan bila shell-nya belum benar.
- `git` dan Python 3.9 atau lebih baru terpasang (sudah diuji pada Python 3.9–3.13).

## Bila ada masalah

| Gejala | Penyebab dan solusi |
|---|---|
| Actions: `Permission denied (publickey)` | Kunci publik belum terpasang (jalankan ulang langkah 3), shell `cronosid` tidak mengizinkan login, atau `sshd_config` membatasi pengguna (`AllowUsers`/`AllowGroups`). |
| Actions: `Host key verification failed` | Isi `DEPLOY_KNOWN_HOSTS` tidak cocok dengan `DEPLOY_HOST`. Tampilkan ulang dengan `bash /root/pasang-bintangkelas.sh --info`. |
| Langkah 3 tidak menampilkan `DEPLOY_KNOWN_HOSTS` | Unduh ulang skrip (versi lama hanya menampilkannya bila `KUNCI_DEPLOY` terbaca dan skrip selesai), lalu jalankan `--info`. |
| Ringkasan menulis *Kunci deploy: BELUM terdaftar* | `KUNCI_DEPLOY` tidak terbaca. Biasanya karena ditulis di baris terpisah. Jalankan ulang dalam satu baris. |
| Actions: `Connection timed out` | Port 22 diblokir firewall (misalnya firewall Google Cloud). |
| Actions: `Permintaan ditolak: commit ... tidak ada di cabang main` | Workflow dijalankan dari cabang selain `main`. Jalankan dari `main`. |
| Situs: *502 Bad Gateway* | Aplikasi mati. Periksa `systemctl status bintangkelas` dan `journalctl -u bintangkelas -n 50`. |
| Situs menampilkan halaman bawaan Virtualmin | Proxy nginx belum terpasang atau tertimpa saat pengaturan domain diubah. Jalankan ulang langkah 3. |
| Langkah 3: *sudah punya `location /` sendiri* | Konfigurasi domain sudah punya `location /`. Hapus blok itu, lalu jalankan ulang, atau pasang proxy secara manual (di bawah). |

Perintah yang berguna di server:

```bash
systemctl status bintangkelas                 # status aplikasi
journalctl -u bintangkelas -f                 # log aplikasi
sudo -u cronosid ~cronosid/bintangkelas/perbarui.sh   # perbarui manual ke versi terbaru di main
```

## Memasang proxy nginx secara manual

Bila tidak memakai `--nginx`, tambahkan ini di dalam blok `server { ... }` domain
(berkasnya biasanya `/etc/nginx/sites-available/bintangkelas.cronosstudio.id.conf`), lalu jalankan
`nginx -t && systemctl reload nginx`:

```nginx
location ^~ /.well-known/ {
	try_files $uri =404;
}
location / {
	proxy_pass http://127.0.0.1:8765;
	proxy_http_version 1.1;
	proxy_set_header Host $host;
	proxy_set_header X-Real-IP $remote_addr;
	proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
	proxy_set_header X-Forwarded-Proto $scheme;
}
```

## Pengaturan lain

Skrip `pasang.sh` membaca variabel lingkungan berikut: `DOMAIN`, `PENGGUNA`, `PORT` (bawaan 8765),
`REPO`, `CABANG` (bawaan `main`), `HOST_SSH`, dan `KUNCI_DEPLOY`. Contoh mengganti port:

```bash
PORT=8766 bash /root/pasang-bintangkelas.sh --nginx
```

## Mencopot

```bash
systemctl disable --now bintangkelas bintangkelas-muat-ulang.path
rm /etc/systemd/system/bintangkelas.service /etc/systemd/system/bintangkelas-muat-ulang.*
systemctl daemon-reload
# Hapus blok "# bintangkelas-proxy ... # akhir bintangkelas-proxy" dari konfigurasi nginx domain,
# lalu: nginx -t && systemctl reload nginx
# Hapus baris "bintangkelas-deploy" dari /home/cronosid/.ssh/authorized_keys
# Terakhir (menghapus semua riwayat latihan!): rm -rf /home/cronosid/bintangkelas
```
