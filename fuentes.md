# Fuentes de búsqueda

El agente recorre esta lista en cada búsqueda y la amplía cuando descubre algo útil.
Ajusta las consultas y países a lo que diga `perfil.md`.
La lista trae ejemplos de varias regiones (Europa, Latinoamérica, remoto global): borra las que no te sirvan y añade las de tu país o sector.

## Portales con sesión (solo en local, con Claude in Chrome)
- **LinkedIn Jobs:** búsqueda con sesión `linkedin.com/jobs/search/?keywords=...&geoId=...` (filtros de fecha y la píldora "Remote" en la barra). El `geoId` de cada país sale en la URL al elegir la ubicación en el buscador: anótalo aquí.
- **LinkedIn, publicaciones:** búsquedas simples como `hiring "<puesto>"` con filtro de la última semana; las que piden enviar el CV a un correo son las más urgentes.
- **Indeed:** `{país}.indeed.com/jobs?q=<puesto>&l=<ciudad o remoto>&fromage=3&sort=date`.
- **Glassdoor:** alertas por correo y búsquedas guardadas.
- **MyGreenhouse** (`my.greenhouse.io/jobs`): junta las ofertas de todas las empresas que usan Greenhouse; pide iniciar sesión.
- **Portal de empleo de tu universidad o de tu colegio profesional:** si tienes acceso, revísalo en cada búsqueda.

## Portales abiertos (sin sesión)
- **Bolsas con API o RSS:** `python3 scripts/buscar_bolsas.py --dias 7` consulta Get on Board (Latinoamérica), We Work Remotely, Himalayas, Arbeitnow (Alemania y Europa), Remotive y Working Nomads. Elige cuáles en `config.json` (`bolsas.fuentes`). Comprueba la ubicación real de cada oferta: muchas son solo para EE. UU.
- **Jobs by Workable:** `jobs.workable.com/search?query=<puesto>&location=<ciudad o país>`.
- **SmartRecruiters:** `https://jobs.smartrecruiters.com/sr-jobs/search?keyword=%22<puesto>%22&limit=100&offset=0` devuelve JSON; la palabra clave va entre comillas y el país se filtra con `location.country`.
- **EU Remote Jobs:** `euremotejobs.com` (remoto en Europa).
- **RemoteOK:** `remoteok.com/api?tag=<etiqueta>`.
- **Landing.jobs** y **Relocate.me** (Europa, a veces con reubicación).

## APIs públicas de ATS (por empresa)
- Greenhouse: `boards-api.greenhouse.io/v1/boards/{empresa}/jobs`
- Lever: `api.lever.co/v0/postings/{empresa}?mode=json`
- Ashby: `api.ashbyhq.com/posting-api/job-board/{empresa}` (con `?includeCompensation=true`, el rango salarial)
- SmartRecruiters: `api.smartrecruiters.com/v1/companies/{empresa}/postings`

### Empresas a vigilar
(añade aquí empresas con su ATS y su identificador)

## Búsquedas en Google
Limita a la última semana y cambia el rol y la región:
- `site:jobs.ashbyhq.com "<puesto>" remote (<región> OR <país>)`
- `site:job-boards.greenhouse.io "<puesto>" remote (<región> OR <país>)`
- `site:jobs.lever.co "<puesto>" remote (<región> OR <país>)`
- `site:apply.workable.com "<puesto>" remote (<región> OR <país>)`

## Por evaluar
(portales vistos o sugeridos que aún no se han probado)
- Ejemplos de portales sin API (mirar en Chrome): Wellfound, TrueUp, Remote Rocketship.

## Descartadas (no volver a poner en la Cola)
Formato: empresa, rol, motivo, fecha.

## Avisos de acceso
- Si Chrome dice "Navigation to this domain is not allowed", no busques otra forma de entrar: pasa la oferta a "Por aplicar".
- Si sale una verificación de Cloudflare, la resuelve el usuario.

## Notas de sesión
(el agente deja aquí lo pendiente para la siguiente sesión)
