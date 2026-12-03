#!/usr/bin/env bash
# Perbarui aplikasi Bintang Kelas ke satu commit di cabang main, lalu muat ulang layanannya.
#
# Dipanggil oleh GitHub Actions lewat SSH sebagai pengguna pemilik aplikasi. Kunci deploy di
# authorized_keys dikunci ke skrip ini (command="..."), dan commit yang diminta dikirim sebagai
# perintah SSH sehingga terbaca di SSH_ORIGINAL_COMMAND. Bisa juga dijalankan langsung:
#   ~/bintangkelas/perbarui.sh            # ke commit terbaru di main
#   ~/bintangkelas/perbarui.sh <commit>   # ke commit tertentu yang ada di main
#
# Skrip ini dipasang oleh pasang.sh ke ~/bintangkelas/perbarui.sh (di luar folder git).

set -euo pipefail

utama() {
  local dasar app permintaan target sebelum sesudah
  dasar="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  app="$dasar/app"
  # shellcheck disable=SC1091
  . "$dasar/pengaturan"           # PORT, LAYANAN, CABANG

  exec 9>"$dasar/.kunci-perbarui"  # satu pembaruan dalam satu waktu
  flock 9

  permintaan="${SSH_ORIGINAL_COMMAND:-${1:-}}"
  git -C "$app" fetch --quiet origin "$CABANG"
  if [ -z "$permintaan" ]; then
    target="$(git -C "$app" rev-parse "origin/$CABANG")"
  elif [[ "$permintaan" =~ ^[0-9a-f]{7,40}$ ]]; then
    target="$permintaan"
  else
    echo "Permintaan ditolak: '$permintaan' bukan kode commit." >&2
    exit 2
  fi
  if ! git -C "$app" merge-base --is-ancestor "$target" "origin/$CABANG" 2>/dev/null; then
    echo "Permintaan ditolak: commit $target tidak ada di cabang $CABANG." >&2
    exit 2
  fi

  git -C "$app" checkout --quiet -B "$CABANG" "$target"
  git -C "$app" reset --quiet --hard "$target"
  echo "Kode diperbarui ke: $(git -C "$app" log -1 --format='%h %s')"

  # Minta systemd me-restart layanan (lewat unit .path yang mengawasi berkas ini).
  sebelum="$(systemctl show "$LAYANAN" -p ActiveEnterTimestampMonotonic --value 2>/dev/null || echo 0)"
  date '+%s %N' > "$dasar/muat-ulang"
  for _ in $(seq 1 60); do
    sleep 0.5
    sesudah="$(systemctl show "$LAYANAN" -p ActiveEnterTimestampMonotonic --value 2>/dev/null || echo 0)"
    if [ "$sesudah" != "$sebelum" ] && systemctl is-active --quiet "$LAYANAN"; then
      break
    fi
  done
  if [ "$sesudah" = "$sebelum" ]; then
    echo "Layanan $LAYANAN tidak di-restart dalam 30 detik. Periksa: systemctl status $LAYANAN-muat-ulang.path" >&2
    exit 1
  fi

  for _ in $(seq 1 30); do
    if python3 - "$PORT" <<'PY' >/dev/null 2>&1
import sys, urllib.request
pembuka = urllib.request.build_opener(urllib.request.ProxyHandler({}))
pembuka.open(f"http://127.0.0.1:{sys.argv[1]}/api/topik", timeout=2).read()
PY
    then
      echo "Berhasil: aplikasi berjalan dengan versi baru."
      return 0
    fi
    sleep 0.5
  done
  echo "Aplikasi tidak merespons di port $PORT setelah di-restart. Periksa: journalctl -u $LAYANAN -n 50" >&2
  exit 1
}

utama "$@"
