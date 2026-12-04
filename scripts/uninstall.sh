#!/bin/sh
# Coolify en español: quita la traducción y deja Coolify como estaba.
DIR=/data/coolify/i18n-es
C=${COOLIFY_CONTAINER:-coolify}
[ "$(id -u)" = 0 ] || { echo "Ejecútalo como root (por ejemplo con sudo)."; exit 1; }

systemctl disable --now coolify-es.timer 2>/dev/null
rm -f /etc/systemd/system/coolify-es.service /etc/systemd/system/coolify-es.timer
systemctl daemon-reload 2>/dev/null

if docker ps --format '{{.Names}}' | grep -qx "$C"; then
  docker exec -u root "$C" sed -i '/coolify-es\.js/d' /var/www/html/resources/views/layouts/base.blade.php
  docker exec -u root "$C" rm -f /var/www/html/public/js/coolify-es.js
  docker exec "$C" php artisan view:clear >/dev/null
fi

rm -rf "$DIR"
echo "✔ Traducción quitada. Recarga el panel de Coolify (Ctrl+F5)."
