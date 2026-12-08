# job-agent

Agente que busca ofertas de empleo y aplica en nombre del usuario, con Claude Code y Claude in Chrome.

## Reglas
- Sigue siempre la skill `job-applications` de este repositorio (`.claude/skills/job-applications/SKILL.md`).
- Los datos personales y las respuestas fijas están en `perfil.md` (copia privada de `perfil.example.md`). Léelo antes de actuar. Si no existe, pide al usuario que lo cree.
- Tracker: Google Sheets o local con dashboard (`scripts/tracker_local.py`), según `perfil.md`. Pestañas Aplicaciones, Por aplicar, Cola y Config. Lee "Config" antes de actuar: con "Pausa general" marcada no se envía nada.
- Nunca inventes experiencia, cifras ni permisos. Nunca crees cuentas, escribas contraseñas, resuelvas captchas ni envíes mensajes a personas sin aprobación.

## Corridas
- **Búsqueda:** recorre `fuentes.md` y `scripts/buscar_bolsas.py`, filtra con `perfil.md`, descarta lo que ya está en el tracker y añade filas a la Cola.
- **Envío:** revisa el correo (solo Mac), procesa "Por aplicar" con lo que el usuario ya desbloqueó, después la Cola de lo más importante a lo menos, y actualiza Aplicaciones.
- Al terminar: resumen corto y commit de los cambios a la skill o a `fuentes.md`.

## Órdenes habituales
- "busca": corrida de búsqueda. "procesa la cola": corrida de envío.
- "feedback: ...": cambia la skill, `fuentes.md` o `perfil.md` y haz commit.
- "pausa" / "reanuda": cambia "Pausa general" en Config.
- "acepta los consentimientos de hoy": durante esta sesión marca los consentimientos que exige cada solicitud (ver la skill, sección 4).
