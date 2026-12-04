<div align="center">

# Coolify en español 🇪🇸

**Traducción completa al español de España del panel de [Coolify](https://coolify.io)**, el PaaS autoalojado de código abierto.

Un solo comando para instalarla, sin tocar tus aplicaciones y sin perderla cuando Coolify se actualiza.

[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green.svg)](LICENSE)
[![Coolify 4.x](https://img.shields.io/badge/Coolify-4.x-6b16ed.svg)](https://coolify.io)
[![Frases traducidas](https://img.shields.io/badge/frases-~6.300-blue.svg)](translations/es.json)
[![Hecho en España](https://img.shields.io/badge/espa%C3%B1ol-de%20Espa%C3%B1a-c60b1e.svg)](#)

<img src="docs/capturas/02-panel.png" alt="Panel de Coolify en español" width="850">

</div>

---

## Índice

- [Qué es](#qué-es)
- [Capturas](#capturas)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Actualizar la traducción](#actualizar-la-traducción)
- [Desinstalar](#desinstalar)
- [Cómo funciona](#cómo-funciona)
- [Consejos y preguntas frecuentes](#consejos-y-preguntas-frecuentes)
- [Colaborar](#colaborar)
- [Aviso](#aviso)

## Qué es

Coolify no tiene traducción oficial al español: solo la pantalla de acceso tiene unas pocas frases traducidas. Este proyecto traduce **todo el panel**: menús, botones, formularios, avisos, ventanas de confirmación, mensajes de error y notificaciones.

- ✅ **Unas 6.300 frases** traducidas a mano, en español de España y tuteando.
- ✅ **Instalación en un minuto** con un solo comando.
- ✅ **Sobrevive a las actualizaciones** de Coolify: se vuelve a aplicar sola.
- ✅ **No toca tus aplicaciones, bases de datos ni configuración.** Solo cambia los textos que ves en el navegador.
- ✅ **Se quita con un comando** y Coolify queda exactamente como estaba.
- ✅ **No envía datos a ningún sitio.** Todo funciona dentro de tu servidor.

## Capturas

| Acceso | Servidor |
| --- | --- |
| <img src="docs/capturas/01-acceso.png" alt="Pantalla de acceso" width="420"> | <img src="docs/capturas/03-servidor.png" alt="Página de un servidor" width="420"> |
| **Nuevo servidor** | **Ajustes** |
| <img src="docs/capturas/04-nuevo-servidor.png" alt="Añadir un servidor" width="420"> | <img src="docs/capturas/05-ajustes.png" alt="Ajustes de la instancia" width="420"> |

## Requisitos

- Coolify **4.x** instalado con el método oficial (el contenedor se llama `coolify`). Probado con la **4.7.10**.
- Acceso **root** por SSH al servidor donde está Coolify.
- Linux con **systemd** (Ubuntu, Debian, Rocky, Alma…).

## Instalación

1. Conéctate por SSH al servidor donde está Coolify.
2. Ejecuta:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/Aminxhm/coolify-es/main/install.sh | sudo bash
   ```

3. Recarga el panel de Coolify con **Ctrl+F5** (en Mac, **Cmd+Shift+R**). ¡Listo!

Verás algo así:

```text
Coolify en español · instalador
✔ Coolify encontrado
✔ Archivos descargados en /data/coolify/i18n-es
✔ Temporizador coolify-es.timer activado
✔ Traducción aplicada

Listo. Recarga el panel de Coolify (Ctrl+F5 o Cmd+Shift+R) y ya lo verás en español.
```

<details>
<summary><b>¿Prefieres revisar el script antes de ejecutarlo?</b> (recomendado en servidores de producción)</summary>

```bash
git clone https://github.com/Aminxhm/coolify-es.git
cd coolify-es
less install.sh          # léelo con calma
sudo ./install.sh        # instala usando los archivos de la carpeta
```

</details>

## Actualizar la traducción

Cuando haya frases nuevas, vuelve a ejecutar el mismo comando de instalación. Descarga la última versión y la aplica sin reiniciar nada:

```bash
curl -fsSL https://raw.githubusercontent.com/Aminxhm/coolify-es/main/install.sh | sudo bash
```

> 💡 Activa **Watch → Custom → Releases** en este repositorio para enterarte de las versiones nuevas.

## Desinstalar

```bash
sudo /data/coolify/i18n-es/uninstall.sh
```

Quita el script del panel, el temporizador y la carpeta `/data/coolify/i18n-es`. Coolify vuelve a estar en inglés tras recargar la página.

## Cómo funciona

Coolify tiene los textos escritos directamente en su código (no usa archivos de idioma), así que no se puede traducir cambiando un ajuste. Este proyecto lo hace así:

```text
          tu navegador                          tu servidor
┌──────────────────────────────┐     ┌────────────────────────────────────┐
│ Panel de Coolify (en inglés) │     │ /data/coolify/i18n-es/             │
│              │               │     │  ├─ coolify-es.js  (traducción)    │
│              ▼               │     │  ├─ apply.sh       (la aplica)     │
│ coolify-es.js cambia cada    │◄────│  └─ uninstall.sh   (la quita)      │
│ texto por su versión en      │     │                                    │
│ español, también los que     │     │ coolify-es.timer: cada 2 minutos   │
│ aparecen después (avisos,    │     │ comprueba que la traducción sigue  │
│ ventanas, Livewire…)         │     │ puesta y la repone si hace falta   │
└──────────────────────────────┘     └────────────────────────────────────┘
```

1. **`coolify-es.js`** contiene el diccionario inglés → español. Se carga al principio de cada página del panel y traduce los textos al vuelo, también los que aparecen después sin recargar (avisos, ventanas, tablas que se actualizan).
2. **`apply.sh`** copia ese archivo dentro del contenedor `coolify` y añade una línea `<script>` en la plantilla principal del panel. Guarda antes una copia de la plantilla original en `/data/coolify/i18n-es/base.blade.php.orig`.
3. **`coolify-es.timer`** ejecuta `apply.sh` cada 2 minutos. Cuando Coolify se actualiza, el contenedor se recrea y pierde la traducción; el temporizador la vuelve a poner sola. Si no hay nada que cambiar, no hace nada.

No se traducen el código, los registros de despliegue, el terminal ni los editores, para no estropear nada de lo que escribes o lees ahí.

## Consejos y preguntas frecuentes

<details>
<summary><b>He instalado y sigo viendo el panel en inglés</b></summary>

- Recarga sin caché: **Ctrl+F5** (Windows/Linux) o **Cmd+Shift+R** (Mac).
- Comprueba que se ha aplicado:

  ```bash
  docker exec coolify grep coolify-es /var/www/html/resources/views/layouts/base.blade.php
  journalctl -t coolify-es
  ```

- Si tu contenedor no se llama `coolify`, instala así: `curl -fsSL …/install.sh | sudo COOLIFY_CONTAINER=nombre bash`.

</details>

<details>
<summary><b>Hay algún texto en inglés</b></summary>

Es normal tras una actualización de Coolify que traiga frases nuevas. [Avísanos con una incidencia](../../issues/new/choose) y la añadimos. Algunos términos se dejan en inglés a propósito porque es como se usan en el día a día: *build*, *webhook*, *proxy*, *token*, *deploy key*, *pull request*.

</details>

<details>
<summary><b>¿Se pierde la traducción al actualizar Coolify?</b></summary>

Durante uno o dos minutos, sí. Después el temporizador la vuelve a aplicar sola. Si tienes prisa, ejecuta `sudo /data/coolify/i18n-es/apply.sh`.

</details>

<details>
<summary><b>¿Hace el panel más lento?</b></summary>

No de forma apreciable. El archivo pesa unos 600 KB, se descarga una vez (el navegador lo guarda en caché hasta que cambia la versión) y cada texto se traduce una sola vez.

</details>

<details>
<summary><b>¿Es seguro?</b></summary>

- El script solo cambia textos en tu navegador; no lee ni envía tus datos.
- En el servidor solo toca dos cosas dentro del contenedor `coolify`: añade el archivo `public/js/coolify-es.js` y una línea en `resources/views/layouts/base.blade.php`. Nada más.
- El código es corto y está aquí para que lo revises: [`install.sh`](install.sh), [`scripts/apply.sh`](scripts/apply.sh), [`src/overlay.js`](src/overlay.js).

</details>

<details>
<summary><b>Un consejo extra: protege el panel con HTTPS</b></summary>

Pon un dominio a Coolify en **Ajustes → Ajustes generales → URL de la instancia**, espera a que tenga certificado y cierra después el puerto 8000 en tu cortafuegos. Así entras siempre por `https://` y no dejas el panel expuesto por IP.

</details>

## Colaborar

Toda ayuda es bienvenida, sobre todo para mantener la traducción al día con cada versión de Coolify. Lee [CONTRIBUTING.md](CONTRIBUTING.md): las traducciones están en un único archivo, [`translations/es.json`](translations/es.json), fácil de editar.

## Aviso

Proyecto **no oficial** creado por la comunidad. No tiene relación con Coolify ni con coolLabs Technologies. «Coolify» es una marca de sus respectivos dueños. Si Coolify publica algún día una traducción oficial al español, usa esa.

Licencia [MIT](LICENSE).

---

<details>
<summary>🇬🇧 English</summary>

**Unofficial, complete Spain-Spanish translation of the [Coolify](https://coolify.io) dashboard** (~6,300 strings). Coolify has no Spanish localization and its UI strings are hard-coded, so this project injects a small script that translates the UI in the browser and a systemd timer that re-applies it after every Coolify update. Install on the Coolify host with:

```bash
curl -fsSL https://raw.githubusercontent.com/Aminxhm/coolify-es/main/install.sh | sudo bash
```

Uninstall with `sudo /data/coolify/i18n-es/uninstall.sh`. MIT licensed. Not affiliated with Coolify.

</details>
