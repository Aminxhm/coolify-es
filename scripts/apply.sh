#!/bin/sh
# Coolify en español: aplica la traducción al contenedor de Coolify.
# Es seguro ejecutarlo muchas veces: solo cambia algo si hace falta.
# El temporizador coolify-es.timer lo ejecuta cada 2 minutos para que
# la traducción vuelva sola después de cada actualización de Coolify.
DIR=/data/coolify/i18n-es
C=${COOLIFY_CONTAINER:-coolify}
F=/var/www/html/resources/views/layouts/base.blade.php
JS=/var/www/html/public/js/coolify-es.js

docker ps --format '{{.Names}}' | grep -qx "$C" || exit 0
[ -f "$DIR/coolify-es.js" ] || exit 0

H=$(md5sum "$DIR/coolify-es.js" | cut -c1-10)
CH=$(docker exec "$C" md5sum "$JS" 2>/dev/null | cut -c1-10)
if [ "$H" != "$CH" ]; then
  docker cp "$DIR/coolify-es.js" "$C:$JS" && docker exec -u root "$C" chmod 644 "$JS"
fi

TAG="<script src=\"/js/coolify-es.js?v=$H\"></script>"
if ! docker exec "$C" grep -qF "$TAG" "$F"; then
  [ -f "$DIR/base.blade.php.orig" ] || docker cp "$C:$F" "$DIR/base.blade.php.orig"
  docker exec -u root "$C" sed -i '/coolify-es\.js/d' "$F"
  docker exec -u root "$C" sed -i "/<head>/a\\    $TAG" "$F"
  docker exec "$C" php artisan view:clear >/dev/null
  logger -t coolify-es "traducción aplicada ($H)" 2>/dev/null || true
fi
