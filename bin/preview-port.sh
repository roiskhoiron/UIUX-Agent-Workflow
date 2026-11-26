#!/usr/bin/env bash
# Usage: preview-port.sh acquire <owner> | release <port> <owner> | who <port>
# Pilih port server pratinjau lokal yang bebas dan kunci untuk <owner> (mis. UX-12-prototyper1).
# Rentang: ${PREVIEW_PORT_MIN:-4100}..${PREVIEW_PORT_MAX:-4199}. acquire mencetak nomor port.
# Lalu jalankan server sendiri, mis.: npx serve -l <port> .   (atau python3 -m http.server <port>)
# Kunci mengikuti design-lock.sh: awali dengan AGENT_LOCK_PID=$PPID di panggilan Bash yang sama.
# Exit 1 = semua port di rentang terpakai. tools/test-states.cjs tidak butuh port ini (ia memakai port acak sendiri).
here="$(cd "$(dirname "$0")" && pwd -P)"
lock="$here/design-lock.sh"
export AGENT_LOCK_PID="${AGENT_LOCK_PID:-$PPID}"
in_use() { # port terbuka di 127.0.0.1?
  if command -v nc >/dev/null 2>&1; then nc -z 127.0.0.1 "$1" >/dev/null 2>&1
  else (exec 3<>"/dev/tcp/127.0.0.1/$1") >/dev/null 2>&1; fi
}
case ${1:-} in
  acquire)
    owner=${2:?usage: preview-port.sh acquire <owner>}
    p=${PREVIEW_PORT_MIN:-4100}; max=${PREVIEW_PORT_MAX:-4199}
    while [ "$p" -le "$max" ]; do
      if ! in_use "$p" && "$lock" acquire "port:$p" "$owner" >/dev/null; then echo "$p"; exit 0; fi
      p=$((p + 1))
    done
    echo "preview-port: semua port ${PREVIEW_PORT_MIN:-4100}-$max terpakai" >&2; exit 1 ;;
  release) "$lock" release "port:${2:?port}" "${3:?owner}" ;;
  who) "$lock" who "port:${2:?port}" ;;
  *) echo "usage: $0 acquire <owner> | release <port> <owner> | who <port>" >&2; exit 2 ;;
esac
