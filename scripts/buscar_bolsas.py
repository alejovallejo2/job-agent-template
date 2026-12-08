#!/usr/bin/env python3
"""Consulta las bolsas de empleo abiertas (API o RSS, sin sesión ni navegador).

Fuentes: Get on Board (LATAM), We Work Remotely (RSS), Himalayas, Arbeitnow
(Alemania y Europa), Remotive y Working Nomads.

Uso:
  python3 scripts/buscar_bolsas.py [--dias 7] [--fuente getonbrd,wwr,...] [--todo]

- Enseña solo los títulos que encajan con config.json y publicados en los
  últimos --dias. Con --todo no filtra por título.
- Una consulta por fuente y por palabra clave; si una fuente responde 429 o
  falla, se anota y se sigue con la siguiente (no se reintenta).
- No envía ningún dato tuyo: solo peticiones GET anónimas.
- Las palabras de búsqueda, los filtros de título y las bolsas que se consultan
  ("fuentes") van en config.json ("bolsas"). Sin config.json configurado, el script no corre.
- Lo que salga se contrasta con las pestañas del tracker y con "Descartadas" de fuentes.md
  antes de añadirlo a la Cola.
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from email.utils import parsedate_to_datetime

from _config import cargar

_CFG = cargar().get("bolsas", {})
CONSULTAS = [c for c in _CFG.get("consultas", []) if c and "<" not in c]
_ENCAJAN = [t for t in _CFG.get("titulos_que_encajan", []) if t and "<" not in t]
_EXCLUIDOS = [t for t in _CFG.get("titulos_excluidos", []) if t and "<" not in t]

if __name__ == "__main__" and not (CONSULTAS and _ENCAJAN):
    sys.exit("Configura config.json primero: copia config.example.json y pon tus puestos "
             "en bolsas.consultas y bolsas.titulos_que_encajan.")

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

ENCAJA = re.compile("|".join(_ENCAJAN or ["(?!)"]), re.I)
FUERA = re.compile(r"\b(" + "|".join(_EXCLUIDOS or ["(?!)"]) + r")\b", re.I)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def sirve(titulo, todo):
    return todo or (ENCAJA.search(titulo) and not FUERA.search(titulo))


def getonbrd(dias, todo):
    """LATAM. La búsqueda ya trae empresa, modalidad, países y salario en USD."""
    vistos, out = set(), []
    for q in CONSULTAS:
        url = ("https://www.getonbrd.com/api/v0/search/jobs?query=" + urllib.parse.quote(q)
               + "&per_page=50&expand=" + urllib.parse.quote('["company"]'))
        for j in json.loads(get(url)).get("data", []):
            a = j["attributes"]
            if j["id"] in vistos or not sirve(a["title"], todo):
                continue
            vistos.add(j["id"])
            if time.time() - int(a.get("published_at") or 0) > dias * 86400:
                continue
            emp = (((a.get("company") or {}).get("data") or {}).get("attributes") or {}).get("name", "?")
            sal = f"USD {a['min_salary']}-{a['max_salary']}" if a.get("min_salary") else "sin salario"
            lugar = f"{a.get('remote_modality')} {','.join(a.get('countries') or [])}"
            out.append((int(a["published_at"]), a["title"], emp, f"{lugar} | {sal} | {a.get('applications_count')} postulados",
                        (j.get("links") or {}).get("public_url", "")))
        time.sleep(1)
    return out


def wwr(dias, todo):
    """Casi todo empresas de EE. UU.: mira la región antes de abrir."""
    out = []
    xml = get("https://weworkremotely.com/remote-jobs.rss")
    for it in re.findall(r"<item>(.*?)</item>", xml, re.S):
        def campo(n):
            m = re.search(rf"<{n}>(.*?)</{n}>", it, re.S)
            return html.unescape(m.group(1).strip()) if m else ""
        titulo = campo("title")
        try:
            ts = parsedate_to_datetime(campo("pubDate")).timestamp()
        except Exception:
            ts = time.time()
        if time.time() - ts > dias * 86400 or not sirve(titulo, todo):
            continue
        emp, _, rol = titulo.partition(": ")
        out.append((int(ts), rol or titulo, emp, campo("region") or "sin región", campo("link").split("?")[0]))
    return out


def himalayas(dias, todo):
    """Mira locationRestrictions: muchas son solo de EE. UU."""
    vistos, out = set(), []
    for q in CONSULTAS:
        d = json.loads(get("https://himalayas.app/jobs/api/search?q=" + urllib.parse.quote(q) + "&limit=20"))
        for j in d.get("jobs", []):
            if j["guid"] in vistos or not sirve(j["title"], todo):
                continue
            vistos.add(j["guid"])
            ts = int(j.get("pubDate") or 0)
            if time.time() - ts > dias * 86400:
                continue
            paises = ",".join(j.get("locationRestrictions") or []) or "sin restricción"
            sal = f"{j.get('currency')} {j.get('minSalary')}-{j.get('maxSalary')}" if j.get("minSalary") else "sin salario"
            out.append((ts, j["title"], j.get("companyName", "?"), f"{paises[:60]} | {sal}", j.get("applicationLink", "")))
        time.sleep(1)
    return out


def arbeitnow(dias, todo):
    """Alemania sobre todo y casi todo presencial: solo enseña lo marcado como remoto
    (con --todo, todo). Descarta títulos en alemán."""
    out = []
    for p in (1, 2):
        d = json.loads(get(f"https://www.arbeitnow.com/api/job-board-api?page={p}"))
        for j in d.get("data", []):
            ts = int(j.get("created_at") or 0)
            if time.time() - ts > dias * 86400 or not sirve(j["title"], todo):
                continue
            if not j.get("remote") and not todo:
                continue
            out.append((ts, j["title"], j.get("company_name", "?"),
                        f"{j.get('location')} | {'remoto' if j.get('remote') else 'no remoto'}", j.get("url", "")))
        time.sleep(1)
    return out


def remotive(dias, todo):
    out = []
    d = json.loads(get("https://remotive.com/api/remote-jobs"))
    for j in d.get("jobs", []):
        try:
            ts = time.mktime(time.strptime(j["publication_date"][:19], "%Y-%m-%dT%H:%M:%S"))
        except Exception:
            ts = time.time()
        if time.time() - ts > dias * 86400 or not sirve(j["title"], todo):
            continue
        out.append((int(ts), j["title"], j.get("company_name", "?"),
                    f"{j.get('candidate_required_location')} | {j.get('salary') or 'sin salario'}", j.get("url", "")))
    return out


def workingnomads(dias, todo):
    out = []
    for j in json.loads(get("https://www.workingnomads.com/api/exposed_jobs/")):
        try:
            ts = time.mktime(time.strptime(j["pub_date"][:19], "%Y-%m-%dT%H:%M:%S"))
        except Exception:
            ts = time.time()
        if time.time() - ts > dias * 86400 or not sirve(j["title"], todo):
            continue
        out.append((int(ts), j["title"], j.get("company_name", "?"), j.get("location") or "sin región", j.get("url", "")))
    return out


FUENTES = {
    "getonbrd": getonbrd,
    "wwr": wwr,
    "himalayas": himalayas,
    "arbeitnow": arbeitnow,
    "remotive": remotive,
    "workingnomads": workingnomads,
}


def main():
    args = sys.argv[1:]
    dias = float(args[args.index("--dias") + 1]) if "--dias" in args else 7.0
    todo = "--todo" in args
    por_defecto = [f for f in _CFG.get("fuentes", []) if f] or list(FUENTES)
    elegidas = args[args.index("--fuente") + 1].split(",") if "--fuente" in args else por_defecto
    for nombre in elegidas:
        fn = FUENTES.get(nombre)
        if not fn:
            print(f"== {nombre}: fuente desconocida ({', '.join(FUENTES)})")
            continue
        try:
            filas = sorted({f[4]: f for f in fn(dias, todo)}.values(), reverse=True)
        except Exception as e:  # 429, sin red, cambio de formato: se anota y se sigue
            print(f"== {nombre}: ERROR {str(e)[:120]} (no reintentar hoy)")
            continue
        print(f"== {nombre}: {len(filas)} ofertas en {dias:g} días")
        for ts, titulo, emp, extra, url in filas:
            print(f"  {time.strftime('%d/%m', time.localtime(ts))} | {titulo[:70]} | {emp[:30]} | {extra[:90]}")
            print(f"        {url}")


if __name__ == "__main__":
    main()
