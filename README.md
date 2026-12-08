# job-agent (plantilla)

Agente de búsqueda de empleo para **Claude Code**: busca ofertas en LinkedIn, Indeed, Glassdoor, portales de ATS y bolsas con API; rellena formularios con **Claude in Chrome**; y lleva un tracker en **Google Sheets** o en un **dashboard local** en tu navegador. Tú apruebas lo importante y haces lo que solo tú puedes hacer (crear cuentas, captchas).

*English: a Claude Code job-search agent template. Copy `perfil.example.md` to `perfil.md`, add your CVs, choose a tracker (Google Sheets or a local dashboard: `python3 scripts/tracker_local.py init`), and run `claude` in this folder. Docs are in Spanish.*

## Qué hace
- **Busca** ofertas según tu perfil y las deja en la pestaña "Cola" del tracker.
- **Aplica** según el nivel de autonomía que elijas en Config: por defecto te enseña cada solicitud antes de enviarla; si lo permites, envía solo las de formulario básico. Los textos en tu nombre siempre te los enseña antes.
- **Te pasa** a "Por aplicar" lo que solo puedes hacer tú: iniciar sesión o crear cuenta, captcha, vídeos, y los consentimientos si no le autorizaste a aceptarlos.
- **Lee tu correo** (solo en Mac, app Mail) para registrar rechazos y avisarte de pruebas o entrevistas. Solo lee; lo único que puede cambiar es marcar como leídos los rechazos y acuses sin tarea.
- **Aprende:** cuando le corriges algo, actualiza la skill o tus notas.

## Requisitos
- **macOS** (los scripts de correo usan la app Mail con AppleScript; la búsqueda funciona en cualquier sistema).
- **Python 3** (solo librería estándar; viene con las Command Line Tools de Xcode: `xcode-select --install`).
- **Claude Code** con un plan que lo incluya: https://claude.com/claude-code
- **Claude in Chrome** (extensión de Chrome conectada a Claude Code), con tus sesiones de LinkedIn e Indeed abiertas en ese Chrome.
- **Conectores** de Claude (opcionales): Google Sheets si usas el tracker en Sheets, y Gmail o Google Drive si quieres. Se activan en claude.ai > Settings > Connectors, con tu propia cuenta. Con el tracker local no hace falta ninguno.

## Instalación
1. **Descarga** el repositorio (o usa "Use this template" en GitHub para tener tu propio repo privado):
   ```bash
   git clone https://github.com/<tu-usuario>/<tu-repo>.git job-agent
   cd job-agent
   ```
2. **Tu perfil:**
   ```bash
   cp perfil.example.md perfil.md
   cp config.example.json config.json
   ```
   Rellena `perfil.md` (datos, CV, qué buscar, cómo responder) y `config.json` (cuentas de correo que el agente no debe leer y palabras de búsqueda). Ninguno de los dos se sube a GitHub.
3. **Tus CV:** copia tus PDF a `cv/` y descríbelos en `perfil.md`.
4. **El tracker**, elige uno:
   - **Local con dashboard:** `python3 scripts/tracker_local.py init` y luego `python3 scripts/tracker_local.py dashboard --abrir`. Los datos quedan en `datos/` (no se suben) y la página se actualiza sola.
   - **Google Sheets:** sigue `plantillas/tracker/README.md` y pon el ID del Sheet en `perfil.md`.
5. **Conexiones:** sigue la sección "Conexiones" de abajo (Claude in Chrome y, si los usas, los conectores de Google).
6. **Correo (opcional, Mac):** la primera vez que corras `python3 scripts/revisar_no_deseado.py`, macOS pedirá permiso para que la Terminal controle Mail.
7. **Arranca:**
   ```bash
   claude
   ```
   y dile, por ejemplo, "busca" o "procesa la cola".

## Conexiones
El repositorio no trae ninguna conexión: cada una se activa en tu propia cuenta de Claude, así que nadie más ve tu navegador, tu correo ni tu Sheet.

### 1. Claude Code
1. Instálalo (Terminal):
   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```
   Abre una Terminal nueva y comprueba con `claude --version`.
2. Escribe `claude` e inicia sesión con tu cuenta de Claude (plan Pro, Max, Team o Enterprise). Tiene que ser inicio de sesión con cuenta, no una clave de API: con clave de API no funcionan Chrome ni los conectores.

### 2. Claude in Chrome (obligatorio)
Es lo que usa el agente para abrir ofertas y rellenar formularios.
1. Instala la extensión "Claude in Chrome" desde la Chrome Web Store e inicia sesión en ella con la misma cuenta de Claude.
2. En la carpeta del repositorio, arranca con `claude --chrome`, o escribe `/chrome` dentro de una sesión.
3. Para no repetirlo cada vez, en `/chrome` elige que quede activado por defecto.
4. Comprueba: `/chrome` debe mostrar "Status: Enabled" y "Extension: Installed". Si no, usa "Reconnect extension" en ese mismo panel.
5. Inicia sesión en LinkedIn, Indeed y los portales que uses en ese Chrome. Las contraseñas las escribes tú, nunca el agente.

En la extensión de VS Code funciona igual: escribe `/chrome` en el panel de Claude.

### 3. Conectores de Google (opcionales)
Solo si eliges el tracker en Google Sheets, o si quieres que el agente lea tu Gmail o tu Drive. Con el tracker local no hacen falta.
1. Entra en https://claude.ai/customize/connectors con la misma cuenta.
2. Pulsa "Connect" en Google Sheets (y en Gmail o Google Drive si los quieres) y autoriza con tu cuenta de Google.
3. Vuelve a Claude Code: los conectores aparecen solos. Compruébalo con `/mcp`.
4. Si uno sale sin autorizar, termina la autorización en claude.ai; si la sesión caducó, escribe `/login` y reconecta desde `/mcp`.

### 4. Prueba final
Dentro de `claude`, pide: "abre una pestaña en Chrome y dime qué título tiene" y, si usas Sheets, "lee la pestaña Config de mi tracker". Si las dos funcionan, ya puedes decir "busca".

Documentación oficial: https://code.claude.com/docs/en/chrome y https://code.claude.com/docs/en/mcp

## Cómo se usa
- `busca`: busca ofertas nuevas y las añade a la Cola.
- `procesa la cola`: aplica de la más importante a la menos importante, y te pide lo que haga falta.
- `feedback: ...`: corrige una regla; el agente actualiza la skill y hace commit.
- `pausa` / `reanuda`: detiene o reanuda los envíos.
- `acepta los consentimientos de hoy`: en esa sesión el agente marca los consentimientos que exige cada solicitud (privacidad, tratamiento de datos, "certifico que la información es correcta"). Nunca marketing ni cookies no necesarias. Si no lo dices, te pregunta una vez al empezar a enviar.

## Privacidad
- `perfil.md`, `config.json`, `cv/` y `datos/` están en `.gitignore`. Antes de hacer público tu propio repo, comprueba con `git status` que no subes nada personal.
- El agente nunca crea cuentas, escribe contraseñas ni resuelve captchas. Solo marca consentimientos si se lo autorizas en esa sesión, y no envía mensajes a personas sin tu OK.
- El sistema de permisos de Claude Code puede bloquear algunos clics aunque lo hayas autorizado. En ese caso el agente deja la solicitud lista y tú marcas la casilla.
- Revisa lo que el agente envía en tu nombre: tú eres responsable de tus solicitudes.

## Estructura
```
CLAUDE.md                          reglas generales para Claude Code
.claude/skills/job-applications/   el procedimiento (búsqueda, formularios, tracker, trucos por ATS)
perfil.example.md                  plantilla de tus datos (copia a perfil.md)
config.example.json                cuentas de correo excluidas y palabras de búsqueda (copia a config.json)
fuentes.md                         dónde buscar y cómo
scripts/buscar_bolsas.py           bolsas con API o RSS
scripts/revisar_no_deseado.py      correo no deseado de la app Mail (Mac)
scripts/marcar_leido.py            marca como leídos rechazos y acuses sin tarea (Mac)
scripts/tracker_local.py           tracker local en CSV y dashboard HTML (sin Google Sheets)
plantillas/tracker/                cabeceras de las pestañas del tracker
cv/                                tus CV (no se suben)
datos/                             tracker local y dashboard (no se suben)
```

## Licencia
MIT.
