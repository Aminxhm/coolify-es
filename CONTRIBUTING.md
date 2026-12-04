# Cómo colaborar

¡Gracias por ayudar! Hay dos formas fáciles de hacerlo.

## 1. Avisar de un texto sin traducir

Abre una [incidencia](../../issues/new/choose) con la plantilla **Texto sin traducir o mal traducido**. Pon el texto exacto que ves en inglés y, si quieres, tu propuesta.

## 2. Corregir o añadir tú la traducción

Todas las traducciones están en un único archivo: [`translations/es.json`](translations/es.json).

```json
"Deploy": "Desplegar",
"Too many requests. Please try again in {0} seconds.": "Demasiadas peticiones. Vuelve a intentarlo en {0} segundos.",
```

- A la izquierda va el texto **exacto** en inglés, como sale en el panel.
- A la derecha, la traducción.
- `{0}`, `{1}`… son datos que cambian (números, nombres…). Déjalos tal cual en la traducción, aunque puedes moverlos de sitio.

Hay además un archivo pequeño, [`translations/es-fragmentos.json`](translations/es-fragmentos.json), con palabras sueltas que solo se traducen dentro de una frase con variables (por ejemplo `name` en «Sort by {0}»). Así no se traducen por error nombres o datos tuyos que coincidan con esas palabras.

Después genera el archivo final y comprueba que funciona:

```bash
python3 src/build.py
node --check dist/coolify-es.js
```

Envía un *pull request* con los cambios de `translations/es.json` y `dist/coolify-es.js`.

## Estilo

- Español de España, tuteando («Guarda los cambios», no «Guarde»).
- Frases cortas y naturales. Mejor «No se ha podido conectar» que «Fallo en la conexión».
- Nombres de marcas y comandos sin traducir: Docker, GitHub, Traefik, `docker compose`…
- Términos técnicos que todo el mundo usa en inglés se quedan en inglés: *build*, *webhook*, *proxy*, *token*, *deploy key*, *pull request*.
- Vocabulario fijo:

| Inglés | Español |
| --- | --- |
| Deploy / Deployment | Desplegar / Despliegue |
| Settings | Ajustes |
| Backup | Copia de seguridad (o copia) |
| Logs | Registros |
| Environment variables | Variables de entorno |
| Health check | Comprobación de estado |
| Destination | Destino |
| Source | Origen |
| Storage | Almacenamiento |

## Extraer los textos de una versión nueva de Coolify

`src/extract.py` busca los textos de la interfaz en el código de Coolify:

```bash
docker exec coolify tar -C /var/www/html -czf - resources/views app lang bootstrap/helpers > coolify-src.tgz
mkdir coolify-src && tar -xzf coolify-src.tgz -C coolify-src
python3 src/extract.py coolify-src textos.json
```

Compara `textos.json` con las claves de `translations/es.json` para ver qué falta.
