#!/usr/bin/env bash
# Coolify en español: instalador.
# Uso:  curl -fsSL https://raw.githubusercontent.com/Aminxhm/coolify-es/main/install.sh | sudo bash
# Volver a ejecutarlo actualiza la traducción a la última versión.
set -euo pipefail

RAW="${COOLIFY_ES_URL:-https://raw.githubusercontent.com/Aminxhm/coolify-es/main}"
DIR=/data/coolify/i18n-es
C=${COOLIFY_CONTAINER:-coolify}
HERE="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || echo /nonexistent)"

ok()   { printf '\033[32m✔\033[0m %s\n' "$1"; }
fail() { printf '\033[31m✘\033[0m %s\n' "$1"; exit 1; }

echo "Coolify en español · instalador"
[ "$(id -u)" = 0 ] || fail "Ejecútalo como root (por ejemplo con sudo)."
command -v docker >/dev/null || fail "No encuentro Docker. ¿Es este el servidor donde está instalado Coolify?"
command -v systemctl >/dev/null || fail "Hace falta systemd (Ubuntu, Debian y la mayoría de distribuciones lo tienen)."
docker ps --format '{{.Names}}' | grep -qx "$C" || fail "No encuentro el contenedor «$C» en marcha. ¿Está Coolify arrancado?"
ok "Coolify encontrado"

mkdir -p "$DIR"
get() { # get <ruta en el repositorio> <destino>
  if [ -f "$HERE/$1" ]; then cp "$HERE/$1" "$2"
  else curl -fsSL "$RAW/$1" -o "$2.tmp" && mv "$2.tmp" "$2"; fi
}
get dist/coolify-es.js   "$DIR/coolify-es.js"
get scripts/apply.sh     "$DIR/apply.sh"
get scripts/uninstall.sh "$DIR/uninstall.sh"
chmod 755 "$DIR/apply.sh" "$DIR/uninstall.sh"
ok "Archivos descargados en $DIR"

cat > /etc/systemd/system/coolify-es.service <<UNIT
[Unit]
Description=Coolify en español (aplica la traducción)
After=docker.service

[Service]
Type=oneshot
ExecStart=$DIR/apply.sh
UNIT
cat > /etc/systemd/system/coolify-es.timer <<UNIT
[Unit]
Description=Coolify en español (vuelve a aplicar la traducción tras las actualizaciones)

[Timer]
OnBootSec=1min
OnUnitActiveSec=2min

[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
systemctl enable --now coolify-es.timer >/dev/null 2>&1
ok "Temporizador coolify-es.timer activado"

"$DIR/apply.sh"
docker exec "$C" grep -q coolify-es.js /var/www/html/resources/views/layouts/base.blade.php \
  || fail "No se ha podido aplicar la traducción. Revisa: journalctl -t coolify-es"
ok "Traducción aplicada"
echo
echo "Listo. Recarga el panel de Coolify (Ctrl+F5 o Cmd+Shift+R) y ya lo verás en español."
echo "Para quitarla:  sudo $DIR/uninstall.sh"
