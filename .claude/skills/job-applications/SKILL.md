---
name: "job-applications"
description: "Procedimiento para buscar ofertas, aplicar en nombre del usuario (LinkedIn, Indeed, Glassdoor, ATS como Greenhouse, Lever, Ashby, Teamtailor, Workday, SmartRecruiters) y llevar su tracker (Google Sheets o local con dashboard). Úsala para cualquier petición de buscar, aplicar, revisar ofertas o actualizar el tracker."
---

# Búsqueda y solicitudes de empleo

Todo lo personal (datos de contacto, CV, salario, permisos, experiencia, respuestas fijas) está en `perfil.md`, en la raíz del repositorio. Léelo al empezar cada sesión. Si `perfil.md` no existe, pide al usuario que copie `perfil.example.md` y lo rellene antes de aplicar a nada.

## 1. Antes de empezar
- Carga de una vez las herramientas de Chrome que vayas a usar (y las de Google Sheets si el tracker es `sheets`).
- Lee la pestaña "Aplicaciones" del tracker **antes de cada solicitud**: si ya aplicó a la misma empresa y rol, no repitas y díselo. Mira también la etiqueta "Applied" de LinkedIn.
- Lee "Descartadas" en `fuentes.md` antes de añadir ofertas a la Cola.
- En sesiones locales en Mac, revisa el correo (sección 8) antes de buscar o enviar.

## 2. El tracker
`perfil.md` (sección 2) dice si es `sheets` o `local`. Las dos opciones tienen las mismas pestañas y columnas (cabeceras en `plantillas/tracker/`).
- **local:** usa `python3 scripts/tracker_local.py` (`add`, `set`, `list`; ver la ayuda del script). Los datos van en `datos/*.csv` y cada cambio regenera `datos/dashboard.html`, que el usuario tiene abierto en el navegador. En la columna Enlace va la URL tal cual. Días esperando la calcula el script. No edites los CSV a mano.
- **sheets:** el ID está en `perfil.md`; las reglas de abajo son para el Sheet.
- Si el usuario quiere otro sitio (Notion, Airtable, otro dashboard), propón cómo adaptarlo antes de cambiar nada.
- **Aplicaciones:** Empresa | Rol | Estado (Aplicado, Contacto, Prueba, Rechazado) | Fecha de aplicación (texto ISO, "2026-01-31") | Canal | Ubicación | Fecha última novedad | Última novedad | Próximo paso | Días esperando (fórmula, no escribas) | Notas | Enlace (`=HYPERLINK(url,"Ver oferta")`) | Correo usado.
  - Filas nuevas: escribe en la primera vacía con `update_formulas`, copia el formato de una fila existente (`copyPaste` `PASTE_FORMAT`) y ordena por la fecha descendente (`sortRange`).
  - En Notas: qué respondiste por el usuario (salario, permiso, ubicación), qué CV usaste y cualquier cosa rara.
- **Por aplicar:** Empresa | Rol | Ubicación | Por qué te toca a ti | Qué responder | Enlace | Hecho (casilla). Para lo que solo puede hacer el usuario: crear cuenta o iniciar sesión, captcha, consentimientos sin autorizar, textos con sus propias palabras, cifras que solo sabe el usuario, vídeos.
- **Cola:** Empresa | Rol | Ubicación | Fuente | Enlace | CV | Nivel | Formulario | Respuestas | Aprobar (casilla) | Estado | Fecha | Notas. La búsqueda añade aquí lo encontrado; la sesión de envío lo procesa.
- **Config:** pausa general, nivel de autonomía, última búsqueda, último envío.
- En Sheets los enlaces son fórmulas: `get_values` devuelve solo el texto ("Abrir oferta"). Para la URL usa `get_spreadsheet` con `includeGridData` y `fields: ["sheets.data.rowData.values.userEnteredValue.formulaValue"]`.
- Actualiza el tracker siempre al terminar, aunque solo haya una solicitud.

## 3. Niveles y la Cola
- **Auto:** todo se responde con datos de `perfil.md`. Se envía sin preguntar si Config lo permite.
- **Revisión:** hay una pregunta abierta, una carta obligatoria o una respuesta que exige criterio. Prepara el texto y enséñaselo antes de enviar.
- **Mensaje:** se aplica por correo o mensaje a una persona. Escribe el borrador; se envía solo con su OK explícito.
- **Por aplicar:** algo de la sección 4. Va a esa pestaña con la razón y lo que hay que responder.
- Procesa la Cola de lo más importante a lo menos (encaje, fecha, salario). Antes de rellenar, lee la descripción completa: si un requisito duro no se cumple, márcala "encaje bajo" con el motivo y sigue.

## 4. Lo que no haces tú
- No creas cuentas, no escribes contraseñas, no resuelves captchas ni verificaciones humanas.
- **Consentimientos de la solicitud:** son del usuario y van a su nombre. Si en el chat de esta sesión te autorizó a aceptarlos (por ejemplo "acepta los consentimientos de hoy"), marca los que la solicitud exige para poder enviarse: tratamiento de datos, privacidad, "certifico que la información es correcta" y verificación de antecedentes. Anótalo en Notas. La autorización vale para esa sesión; en la siguiente, pregunta una vez al empezar a enviar. Sin autorización, deja el formulario completo en una pestaña y dile qué casilla marcar y qué botón pulsar.
- Aunque estén autorizados, no aceptas: marketing, newsletters, alertas, cookies no necesarias, ni los términos de una cuenta nueva.
- Si el sistema de permisos de Claude Code bloquea un clic, no lo rodees: deja la solicitud lista y avisa al usuario.
- No escribes números de documentos de identidad ni números fiscales: los escribe el usuario.
- No envías correos ni mensajes a personas sin su OK explícito.
- No inventas experiencia, cifras, años, permisos ni datos de otras personas.
- Cookies: rechaza las no necesarias.
- Si Chrome dice "Navigation to this domain is not allowed" o sale una verificación de Cloudflare, no la rodees: pasa la oferta a Por aplicar.

## 5. Cómo responder
- Usa solo lo que dice `perfil.md`. Si falta algo, pregunta una vez y propón guardarlo en `perfil.md`.
- Rellena los campos con los datos de `perfil.md`. Si el perfil dice que se completen también los opcionales (experiencia, educación, idiomas, certificados, skills), hazlo aunque el CV ya esté subido.
- Teléfono y país según la oferta (por ejemplo, el prefijo del país de la vacante si el perfil lo indica). Comprueba el número completo en la revisión final.
- No suscribas al usuario a nada que no haya pedido: en LinkedIn desmarca "Follow company" y en Indeed deja sin marcar las alertas de empleo.
- Textos en su nombre: con el idioma, el tono y las reglas de `perfil.md` (sección 11), y solo con hechos de su CV o del perfil. Las cartas opcionales, según diga el perfil.
- Encuestas voluntarias: responde lo que diga `perfil.md`.

## 6. Trucos por plataforma
- **Navegador:** un solo dominio por `browser_batch` (el permiso de JavaScript es por dominio). La salida de `javascript_tool` es corta y no admite `? & =`: reemplázalos antes de devolver. Si una pestaña muestra "Cannot access a chrome-extension:// URL of different extension", otra extensión (por ejemplo un gestor de contraseñas) tapa la página: déjala para el usuario. Cierra las pestañas de solicitudes enviadas después de leer la página de confirmación (a veces ofrece referencias u otro paso).
- **LinkedIn Easy Apply:** el formulario es `dialog[open]`. Revisa el contador de páginas tras cada "Next". Los radios Sí/No no tienen label: haz click en el `input[type=radio]` según el texto de su `parentElement`. Hay un límite diario de unas 30 solicitudes. Comprueba qué CV quedó marcado (`aria-label` del radio).
- **LinkedIn, búsqueda:** la búsqueda con sesión `jobs/search/?keywords=...&geoId=...` deja el id en `currentJobId`; la descripción está tras "About the job"; el enlace externo va en el botón "Apply" (parámetro `url`). La API de invitados devuelve 429 tras muchas páginas: no insistas. No uses la API interna `/voyager/` (exige leer la cookie de sesión).
- **Indeed:** usa el dominio de Indeed del país del usuario (`{país}.indeed.com/viewjob?jk=...`), que es donde tiene la sesión. El botón de solicitar con Indeed (el texto cambia con el idioma) abre `smartapply.indeed.com`: CV, preguntas por páginas y revisión. Los campos numéricos solo aceptan números. Tras unas 5 ofertas seguidas puede salir Cloudflare.
- **Glassdoor:** la solicitud rápida usa el mismo formulario de Indeed; la solicitud en el sitio de la empresa abre una pestaña nueva fuera del grupo.
- **Greenhouse (`job-boards.greenhouse.io`):** los desplegables son react-select: click real en el combobox y luego en la opción. API pública: `boards-api.greenhouse.io/v1/boards/{empresa}/jobs/{id}?questions=true` da descripción, ubicación y preguntas sin abrir el navegador.
- **Lever:** `jobs.lever.co/{empresa}/{id}/apply`; API `api.lever.co/v0/postings/{empresa}/{id}`.
- **Ashby:** el CV va en `input[name=_systemfield_resume]`; la ubicación suele exigir click real, escribir y elegir. API `api.ashbyhq.com/posting-api/job-board/{empresa}`.
- **Teamtailor (`.../jobs/{id}/applications/new`):** rechaza primero las cookies no necesarias, porque el banner roba el foco y vacía lo escrito. Escribe el teléfono con prefijo internacional (+...) para que fije el país. La dirección tiene autocompletado: elige una opción. Algunas ofertas piden vídeo: es del usuario.
- **Workable (`apply.workable.com/{empresa}/j/{id}/apply`):** campos por `name` (`firstname`, `QA_...`); escribe con foco y teclado real.
- **Workday (`*.myworkdayjobs.com`):** la cuenta la crea el usuario. Ids estables (`workExperience-N--jobTitle`, fechas mes y año separados); "Add Another" añade bloques; skills con búsqueda y casillas.
- **SuccessFactors:** sube el CV antes de rellenar (el formulario se reinicia y suele autocompletar la experiencia desde el CV). Los combobox se abren con `focus()` y `click()`; las listas largas (países) solo filtran con texto parcial escrito con teclado real.
- **SmartRecruiters:** API `api.smartrecruiters.com/v1/companies/{empresa}/postings/{id}`; el formulario usa shadow DOM: escribe con clicks y teclado reales.
- **Portales que obligan a registrarse** (Salesforce, Workday, iCIMS, amazon.jobs): a Por aplicar.

## 7. Búsqueda
- La lista de fuentes y recetas está en `fuentes.md`: recórrela entera en cada búsqueda.
- `python3 scripts/buscar_bolsas.py --dias 7` consulta bolsas con API o RSS sin navegador (palabras y bolsas elegidas en `config.json`).
- Filtra con `perfil.md` (títulos, ubicación, salario, idioma). Una duda de permiso o modalidad no es motivo de descarte: va a la Cola con la duda escrita.

## 8. Correo (solo macOS, app Mail)
- `python3 scripts/revisar_no_deseado.py` lista el correo no deseado de todas las cuentas, salvo las excluidas en `config.json`. Lee la lista entera; si hay algo de un proceso, avísalo al principio de la respuesta.
- Lee los correos recientes de procesos (rechazos, pruebas, entrevistas) y actualiza "Aplicaciones". El asunto engaña: lee el cuerpo.
- `python3 scripts/marcar_leido.py "cuenta::remitente::asunto"` enseña los rechazos y acuses; con `--apply` los marca como leídos. Solo los que no traen tarea. Es la única modificación permitida en Mail.
- Nunca leas las cuentas excluidas. Al imprimir texto de correos, oculta enlaces, códigos y credenciales.

## 9. Al terminar
- Resumen corto: enviadas, en la Cola esperando aprobación, en Por aplicar, qué necesitas del usuario (de lo más importante a lo menos) y qué aprendiste.
- Anota en `fuentes.md` lo que quede pendiente para la siguiente sesión.

## 10. Aprendizaje
- Feedback del usuario ("feedback: ..." o correcciones): actualiza esta skill, `fuentes.md` o `perfil.md` en el momento y haz commit.
- Trucos nuevos de un ATS o una fuente: añádelos a la sección 6 o a `fuentes.md`. Sé breve y no dupliques.
- Nunca cambies por tu cuenta las reglas de qué responder en su nombre: proponlo en el resumen.
