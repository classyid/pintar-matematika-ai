#!/usr/bin/env bash
# Pasang atau perbarui aplikasi Bintang Kelas (Pintar Matematika) di server. Jalankan sebagai root:
#
#   bash pasang.sh            pasang/perbarui aplikasi sebagai layanan systemd
#   bash pasang.sh --nginx    sekaligus teruskan domain ke aplikasi lewat nginx (reverse proxy)
#
# Untuk deploy otomatis dari GitHub Actions, sertakan kunci publik deploy:
#   KUNCI_DEPLOY="ssh-ed25519 AAAA... bintangkelas-deploy" bash pasang.sh --nginx
# (KUNCI_DEPLOY=... harus di baris yang sama dengan perintah bash.)
#
# Menampilkan ulang isi secret GitHub (DEPLOY_KNOWN_HOSTS dll.) tanpa memasang apa pun:
#   bash pasang.sh --info
#
# Pengaturan lain lewat variabel lingkungan (nilai bawaan tertulis di bawah), misalnya PORT=8766.
# Menjalankan ulang skrip ini aman: kode diperbarui dan data latihan tidak tersentuh.

set -euo pipefail

DOMAIN="${DOMAIN:-bintangkelas.cronosstudio.id}"
PENGGUNA="${PENGGUNA:-cronosid}"
PORT="${PORT:-8765}"
REPO="${REPO:-https://github.com/hidayat365/pintar-matematika.git}"
CABANG="${CABANG:-main}"
LAYANAN="${LAYANAN:-bintangkelas}"
HOST_SSH="${HOST_SSH:-35.219.126.19}"
KUNCI_DEPLOY="${KUNCI_DEPLOY:-}"
UNIT_DIR="${UNIT_DIR:-/etc/systemd/system}"
NGINX_DIRS="${NGINX_DIRS:-/etc/nginx/sites-available /etc/nginx/sites-enabled /etc/nginx/conf.d}"
CADANGAN_DIR="${CADANGAN_DIR:-/root/bintangkelas-cadangan}"

PASANG_PROXY=0
INFO_SAJA=0
for arg in "$@"; do
  case "$arg" in
    --nginx) PASANG_PROXY=1 ;;
    --info) INFO_SAJA=1 ;;
    -h|--help) sed -n '2,17p' "$0"; exit 0 ;;
    *) echo "Pilihan tidak dikenal: $arg (lihat: bash $0 --help)" >&2; exit 2 ;;
  esac
done

info() { printf '\n==> %s\n' "$*"; }
gagal() { printf '\nGAGAL: %s\n' "$*" >&2; exit 1; }

cd /
[ "$(id -u)" -eq 0 ] || gagal "jalankan skrip ini sebagai root (misalnya lewat Webmin > Others > Terminal, atau dengan sudo)."
getent passwd "$PENGGUNA" >/dev/null || gagal "pengguna '$PENGGUNA' tidak ditemukan di server ini."
command -v git >/dev/null || gagal "git belum terpasang. Pasang dulu: apt install git   (atau: dnf install git)"
PYTHON="$(command -v python3 || true)"
[ -n "$PYTHON" ] || gagal "python3 belum terpasang. Pasang dulu: apt install python3   (atau: dnf install python3)"
"$PYTHON" -c 'import sys; sys.exit(sys.version_info < (3, 9))' \
  || gagal "butuh Python 3.9 atau lebih baru (yang terpasang: $("$PYTHON" -V 2>&1))."
SYSTEMCTL="$(command -v systemctl || true)"
[ -n "$SYSTEMCTL" ] || gagal "systemctl tidak ditemukan; skrip ini membutuhkan systemd."
case "$PORT" in ''|*[!0-9]*) gagal "PORT harus berupa angka (sekarang: '$PORT')." ;; esac

RUMAH="$(getent passwd "$PENGGUNA" | cut -d: -f6)"
SHELL_PENGGUNA="$(getent passwd "$PENGGUNA" | cut -d: -f7)"
GRUP="$(id -gn "$PENGGUNA")"
DASAR="$RUMAH/bintangkelas"
APP="$DASAR/app"
DATA="$DASAR/data"
sebagai() { runuser -u "$PENGGUNA" -- "$@"; }

# Isi secret GitHub Actions. Selalu ditampilkan di akhir, atau sendirian dengan --info.
ringkasan_github() {
  local ak="$RUMAH/.ssh/authorized_keys" pub port_ssh awalan ada=0
  port_ssh="$(sshd -T 2>/dev/null | awk '$1 == "port" { print $2; exit }' || true)"
  port_ssh="${port_ssh:-22}"
  awalan="$HOST_SSH"
  [ "$port_ssh" = 22 ] || awalan="[$HOST_SSH]:$port_ssh"

  echo "Isi secret di GitHub: Settings > Secrets and variables > Actions > New repository secret"
  echo
  echo "  DEPLOY_HOST         $HOST_SSH"
  echo "  DEPLOY_USER         $PENGGUNA"
  [ "$port_ssh" = 22 ] || echo "  DEPLOY_PORT         $port_ssh"
  echo "  DEPLOY_SSH_KEY      isi berkas kunci RAHASIA 'bintangkelas-deploy' di komputer Anda (bukan yang .pub)"
  echo "  DEPLOY_KNOWN_HOSTS  salin SEMUA baris di antara dua garis berikut:"
  echo "------------------------------------------------------------------------"
  for pub in /etc/ssh/ssh_host_ed25519_key.pub /etc/ssh/ssh_host_ecdsa_key.pub /etc/ssh/ssh_host_rsa_key.pub; do
    if [ -r "$pub" ]; then
      echo "$awalan $(cut -d' ' -f1,2 "$pub")"
      ada=1
    fi
  done
  if [ "$ada" -eq 0 ]; then
    echo "(kunci host SSH tidak ditemukan di /etc/ssh; dari komputer Anda jalankan: ssh-keyscan -p $port_ssh $HOST_SSH)"
  fi
  echo "------------------------------------------------------------------------"
  echo
  if [ -r "$ak" ] && grep -q "bintangkelas-deploy" "$ak"; then
    echo "Kunci deploy : sudah terdaftar untuk $PENGGUNA."
  else
    echo "Kunci deploy : BELUM terdaftar untuk $PENGGUNA. Jalankan dalam SATU baris (isi dengan isi berkas .pub):"
    echo "  KUNCI_DEPLOY=\"ssh-ed25519 AAAA... bintangkelas-deploy\" bash $0 --nginx"
  fi
  case "$SHELL_PENGGUNA" in
    */nologin|*/false|"")
      echo "PERHATIAN    : shell $PENGGUNA adalah '$SHELL_PENGGUNA', jadi SSH dari GitHub Actions akan ditolak."
      echo "               Aktifkan login SSH untuk $PENGGUNA di Virtualmin, atau: chsh -s /bin/bash $PENGGUNA" ;;
  esac
}

# Kunci deploy hanya boleh menjalankan perbarui.sh: tanpa shell, tanpa terowongan port.
daftarkan_kunci() {
  local ak="$RUMAH/.ssh/authorized_keys" baris
  install -d -o "$PENGGUNA" -g "$GRUP" -m 700 "$RUMAH/.ssh"
  [ -e "$ak" ] || install -o "$PENGGUNA" -g "$GRUP" -m 600 /dev/null "$ak"
  baris="restrict,command=\"$DASAR/perbarui.sh\" $KUNCI_JENIS $KUNCI_ISI bintangkelas-deploy"
  grep -vF "$KUNCI_ISI" "$ak" > "$ak.baru" || true
  echo "$baris" >> "$ak.baru"
  cat "$ak.baru" > "$ak"
  rm -f "$ak.baru"
  echo "Kunci deploy terdaftar di $ak (hanya bisa menjalankan $DASAR/perbarui.sh)."
}

if [ "$INFO_SAJA" -eq 1 ]; then
  ringkasan_github
  exit 0
fi

# Periksa KUNCI_DEPLOY sejak awal, sebelum mengubah apa pun.
KUNCI_JENIS="" KUNCI_ISI=""
if [ -n "$KUNCI_DEPLOY" ]; then
  read -r KUNCI_JENIS KUNCI_ISI _ <<<"$KUNCI_DEPLOY"
  case "$KUNCI_JENIS" in
    ssh-ed25519|ssh-rsa|ecdsa-sha2-*) ;;
    *) gagal "KUNCI_DEPLOY harus berupa kunci PUBLIK (isi berkas .pub), diawali ssh-ed25519 atau ssh-rsa." ;;
  esac
  if command -v ssh-keygen >/dev/null; then
    ssh-keygen -l -f /dev/stdin <<<"$KUNCI_JENIS $KUNCI_ISI" >/dev/null 2>&1 \
      || gagal "KUNCI_DEPLOY bukan kunci publik SSH yang sah."
  fi
fi

# Port harus kosong, kecuali yang memakainya adalah layanan ini sendiri (saat memperbarui).
if command -v ss >/dev/null && ss -ltnH "sport = :$PORT" 2>/dev/null | grep -q .; then
  systemctl is-active --quiet "$LAYANAN" 2>/dev/null \
    || gagal "port $PORT sudah dipakai program lain. Pilih port lain, misalnya: PORT=8766 bash $0"
fi

info "Mengambil kode aplikasi ($REPO, cabang $CABANG)"
install -d -o "$PENGGUNA" -g "$GRUP" -m 750 "$DASAR"
install -d -o "$PENGGUNA" -g "$GRUP" -m 700 "$DATA"
if [ -d "$APP/.git" ]; then
  sebagai git -C "$APP" fetch --quiet origin "$CABANG"
  sebagai git -C "$APP" checkout --quiet -B "$CABANG" "origin/$CABANG"
  sebagai git -C "$APP" reset --quiet --hard "origin/$CABANG"
else
  sebagai git clone --quiet --branch "$CABANG" "$REPO" "$APP"
fi
echo "Versi terpasang: $(sebagai git -C "$APP" log -1 --format='%h %s')"

# Pengaturan yang dibaca perbarui.sh, dan skrip pembaruan di luar folder git (agar tidak
# tertimpa saat kode diperbarui).
printf 'PORT=%s\nLAYANAN=%s\nCABANG=%s\n' "$PORT" "$LAYANAN" "$CABANG" > "$DASAR/pengaturan"
chown "$PENGGUNA:$GRUP" "$DASAR/pengaturan"
install -o "$PENGGUNA" -g "$GRUP" -m 750 "$APP/deploy/perbarui.sh" "$DASAR/perbarui.sh"
[ -e "$DASAR/muat-ulang" ] || install -o "$PENGGUNA" -g "$GRUP" -m 640 /dev/null "$DASAR/muat-ulang"

info "Memasang layanan systemd '$LAYANAN' (berjalan sebagai $PENGGUNA di 127.0.0.1:$PORT)"
cat > "$UNIT_DIR/$LAYANAN.service" <<EOF
[Unit]
Description=Bintang Kelas - latihan soal SD ($DOMAIN)
After=network.target

[Service]
User=$PENGGUNA
Group=$GRUP
WorkingDirectory=$APP
ExecStart=$PYTHON $APP/app.py --host 127.0.0.1 --port $PORT --db $DATA/latihan.db
Environment=PYTHONUNBUFFERED=1
Restart=on-failure
RestartSec=3
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full

[Install]
WantedBy=multi-user.target
EOF
# Pengguna biasa tidak boleh me-restart layanan sistem. Sebagai gantinya, perbarui.sh menulis
# berkas "muat-ulang"; systemd mengawasi berkas itu dan me-restart layanan.
cat > "$UNIT_DIR/$LAYANAN-muat-ulang.path" <<EOF
[Unit]
Description=Awasi permintaan muat ulang Bintang Kelas

[Path]
PathChanged=$DASAR/muat-ulang
Unit=$LAYANAN-muat-ulang.service

[Install]
WantedBy=multi-user.target
EOF
cat > "$UNIT_DIR/$LAYANAN-muat-ulang.service" <<EOF
[Unit]
Description=Muat ulang layanan Bintang Kelas

[Service]
Type=oneshot
ExecStart=$SYSTEMCTL restart $LAYANAN.service
EOF
systemctl daemon-reload
systemctl enable --quiet "$LAYANAN" "$LAYANAN-muat-ulang.path"
systemctl restart "$LAYANAN" "$LAYANAN-muat-ulang.path"

info "Memeriksa aplikasi di http://127.0.0.1:$PORT"
siap=0
for _ in $(seq 1 30); do
  if "$PYTHON" - "$PORT" <<'PY' >/dev/null 2>&1
import sys, urllib.request
pembuka = urllib.request.build_opener(urllib.request.ProxyHandler({}))
pembuka.open(f"http://127.0.0.1:{sys.argv[1]}/api/topik", timeout=2).read()
PY
  then siap=1; break; fi
  sleep 0.5
done
if [ "$siap" -ne 1 ]; then
  journalctl -u "$LAYANAN" -n 30 --no-pager 2>/dev/null || true
  gagal "aplikasi tidak merespons di port $PORT. Lihat log di atas."
fi
echo "Aplikasi berjalan."

pasang_nginx() {
  local f
  if ! command -v nginx >/dev/null; then
    echo "nginx tidak ditemukan. Atur reverse proxy secara manual (lihat deploy/README.md)."
    return 1
  fi

  # Berkas konfigurasi yang memuat "server_name ... <domain> ...;". Symlink di sites-enabled
  # dilewati (grep -r tidak mengikutinya), jadi setiap berkas hanya diubah sekali.
  local pola="^[[:space:]]*server_name[[:space:]]([^;]*[[:space:]])?${DOMAIN//./\\.}([[:space:]]|;)"
  local berkas=()
  # shellcheck disable=SC2086  # NGINX_DIRS sengaja dipisah per spasi
  mapfile -t berkas < <(grep -rlE "$pola" $NGINX_DIRS 2>/dev/null | sort -u || true)
  if [ "${#berkas[@]}" -eq 0 ]; then
    echo "Blok server nginx untuk $DOMAIN tidak ditemukan di: $NGINX_DIRS"
    echo "Pastikan domainnya sudah dibuat di Virtualmin, atau atur proxy secara manual (lihat deploy/README.md)."
    return 1
  fi
  for f in "${berkas[@]}"; do
    if sed '/# bintangkelas-proxy/,/# akhir bintangkelas-proxy/d' "$f" \
         | grep -qE '^[[:space:]]*location[[:space:]]+/[[:space:]]*\{'; then
      echo "$f sudah punya 'location / { ... }' sendiri, jadi tidak diubah otomatis."
      echo "Hapus atau ubah blok itu, lalu jalankan ulang skrip ini, atau atur manual (lihat deploy/README.md)."
      return 1
    fi
  done

  if command -v getenforce >/dev/null && [ "$(getenforce)" = "Enforcing" ]; then
    setsebool -P httpd_can_network_connect 1   # izinkan nginx meneruskan ke port lokal (SELinux)
  fi

  local stempel cadangan
  stempel="$(date +%Y%m%d%H%M%S)"
  install -d -m 700 "$CADANGAN_DIR"            # cadangan di luar folder nginx agar tidak ikut dimuat
  for f in "${berkas[@]}"; do
    cadangan="$CADANGAN_DIR/$(echo "${f#/}" | tr / _).$stempel"
    cp -p "$f" "$cadangan"
    # Hapus blok lama (bila skrip pernah dijalankan), lalu sisipkan blok baru tepat setelah setiap
    # baris server_name domain ini. Lokasi /.well-known/ dibiarkan dilayani dari folder situs agar
    # perpanjangan sertifikat Let's Encrypt dari Virtualmin tetap berjalan.
    sed -i '/# bintangkelas-proxy/,/# akhir bintangkelas-proxy/d' "$f"
    local ada_wk=0
    grep -qE 'location[^{]*/\.well-known' "$f" && ada_wk=1
    awk -v dom="$DOMAIN" -v port="$PORT" -v ada_wk="$ada_wk" '
      { print }
      $1 == "server_name" {
        cocok = 0
        for (i = 2; i <= NF; i++) { t = $i; sub(/;$/, "", t); if (t == dom) cocok = 1 }
        if (cocok) {
          match($0, /^[ \t]*/); ind = substr($0, 1, RLENGTH)
          print ind "# bintangkelas-proxy: diteruskan ke aplikasi (dipasang oleh deploy/pasang.sh)"
          if (ada_wk == 0) {
            print ind "location ^~ /.well-known/ {"
            print ind "\ttry_files $uri =404;"
            print ind "}"
          }
          print ind "location / {"
          print ind "\tproxy_pass http://127.0.0.1:" port ";"
          print ind "\tproxy_http_version 1.1;"
          print ind "\tproxy_set_header Host $host;"
          print ind "\tproxy_set_header X-Real-IP $remote_addr;"
          print ind "\tproxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;"
          print ind "\tproxy_set_header X-Forwarded-Proto $scheme;"
          print ind "}"
          print ind "# akhir bintangkelas-proxy"
        }
      }' "$f" > "$f.baru"
    cat "$f.baru" > "$f"
    rm -f "$f.baru"
    echo "Proxy ditambahkan ke $f (cadangan: $cadangan)"
  done

  if ! nginx -t >/dev/null 2>&1; then
    nginx -t || true
    for f in "${berkas[@]}"; do
      cp -p "$CADANGAN_DIR/$(echo "${f#/}" | tr / _).$stempel" "$f"
    done
    echo "Konfigurasi nginx tidak lolos pemeriksaan (nginx -t), jadi perubahan dibatalkan dan berkas dikembalikan."
    return 1
  fi
  systemctl reload nginx
  echo "nginx dimuat ulang. $DOMAIN sekarang diteruskan ke aplikasi."
}

if [ -n "$KUNCI_DEPLOY" ]; then
  info "Mendaftarkan kunci deploy GitHub Actions untuk $PENGGUNA"
  daftarkan_kunci
fi

PROXY_GAGAL=0
if [ "$PASANG_PROXY" -eq 1 ]; then
  info "Meneruskan $DOMAIN ke aplikasi lewat nginx"
  pasang_nginx || PROXY_GAGAL=1
fi

info "Selesai"
cat <<EOF
Aplikasi : $APP
Data     : $DATA/latihan.db
Layanan  : systemctl status $LAYANAN   |   log: journalctl -u $LAYANAN -f
Perbarui : otomatis dari GitHub Actions, atau jalankan ulang skrip ini
EOF
if [ "$PASANG_PROXY" -ne 1 ]; then
  echo
  echo "Langkah berikutnya: teruskan $DOMAIN ke http://127.0.0.1:$PORT/"
  echo "  jalankan ulang dengan --nginx, atau atur manual (lihat deploy/README.md)."
fi

info "Secret untuk GitHub Actions"
ringkasan_github

if [ "$PROXY_GAGAL" -eq 1 ]; then
  gagal "proxy nginx belum terpasang (lihat pesan di bagian nginx di atas). Aplikasinya sendiri sudah berjalan di port $PORT."
fi
exit 0
