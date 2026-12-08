#!/usr/bin/env python3
"""Tracker local (sin Google Sheets): CSV en datos/ y un dashboard HTML.

Para quien no quiere usar Google Sheets. Los datos se quedan en tu Mac, en la
carpeta datos/ (no se sube a GitHub). Cada cambio regenera datos/dashboard.html,
que se abre en el navegador y se recarga solo cada 2 minutos.

Uso:
  python3 scripts/tracker_local.py init
      crea datos/ con las cuatro pestañas (copia de plantillas/tracker/)
  python3 scripts/tracker_local.py add Aplicaciones '{"Empresa": "X", "Rol": "Y", ...}'
      añade una fila (las columnas que falten quedan vacías)
  python3 scripts/tracker_local.py set Aplicaciones 3 Estado Rechazado
      cambia una celda (la fila 1 es la primera fila de datos)
  python3 scripts/tracker_local.py list Cola [Estado=Pendiente]
      enseña las filas, con un filtro opcional columna=valor
  python3 scripts/tracker_local.py dashboard [--abrir]
      regenera el dashboard (y lo abre en el navegador con --abrir)

Pestañas: Aplicaciones, "Por aplicar", Cola, Config. En modo local la columna
Enlace lleva la URL tal cual (no una fórmula HYPERLINK).
Solo librería estándar de Python 3.
"""
import csv
import datetime as dt
import html
import json
import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "datos")
PLANTILLAS = os.path.join(RAIZ, "plantillas", "tracker")
PESTANAS = ["Aplicaciones", "Por aplicar", "Cola", "Config"]


def ruta(p):
    if p not in PESTANAS:
        sys.exit(f"Pestaña desconocida: {p}. Usa una de: {', '.join(PESTANAS)}")
    return os.path.join(DATOS, p + ".csv")


def leer(p):
    r = ruta(p)
    if not os.path.exists(r):
        sys.exit("No existe datos/. Corre primero: python3 scripts/tracker_local.py init")
    with open(r, newline="", encoding="utf-8") as f:
        filas = list(csv.reader(f))
    return filas[0], filas[1:]


def escribir(p, cab, filas):
    tmp = ruta(p) + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(filas)
    os.replace(tmp, ruta(p))


def init():
    os.makedirs(DATOS, exist_ok=True)
    for p in PESTANAS:
        destino = ruta(p)
        if os.path.exists(destino):
            print(f"ya existe: datos/{p}.csv")
        else:
            shutil.copy(os.path.join(PLANTILLAS, p + ".csv"), destino)
            print(f"creado: datos/{p}.csv")
    dashboard()


def add(p, js):
    cab, filas = leer(p)
    datos = json.loads(js)
    desconocidas = [k for k in datos if k not in cab]
    if desconocidas:
        sys.exit(f"Columnas que no existen en {p}: {desconocidas}. Columnas: {cab}")
    filas.append([str(datos.get(c, "")) for c in cab])
    escribir(p, cab, filas)
    print(f"{p}: fila {len(filas)} añadida")
    dashboard()


def set_(p, n, col, valor):
    cab, filas = leer(p)
    if col not in cab:
        sys.exit(f"Columna desconocida: {col}. Columnas: {cab}")
    i = int(n) - 1
    if not 0 <= i < len(filas):
        sys.exit(f"{p} tiene {len(filas)} filas de datos")
    filas[i] += [""] * (len(cab) - len(filas[i]))
    filas[i][cab.index(col)] = valor
    escribir(p, cab, filas)
    print(f"{p}: fila {n}, {col} = {valor}")
    dashboard()


def list_(p, filtro=None):
    cab, filas = leer(p)
    if filtro:
        col, _, val = filtro.partition("=")
        filas = [f for f in filas if col in cab and f[cab.index(col)].strip().lower() == val.strip().lower()]
    print(" | ".join(["#"] + cab))
    for n, f in enumerate(leer(p)[1], 1):
        if f in filas:
            print(" | ".join([str(n)] + f))


def _dicts(p):
    cab, filas = leer(p)
    return [dict(zip(cab, f + [""] * (len(cab) - len(f)))) for f in filas]


def _fecha(s):
    try:
        return dt.date.fromisoformat(s.strip()[:10])
    except ValueError:
        return None


def dashboard(abrir=False):
    hoy = dt.date.today()
    apl = _dicts("Aplicaciones")
    por = _dicts("Por aplicar")
    cola = _dicts("Cola")
    config = {r.get("Ajuste", ""): r.get("Valor", "") for r in _dicts("Config")}

    for r in apl:
        d = _fecha(r.get("Fecha de aplicación", ""))
        r["Días esperando"] = "" if not d or r.get("Estado") == "Rechazado" else str((hoy - d).days)

    estados = {}
    for r in apl:
        estados[r.get("Estado") or "Sin estado"] = estados.get(r.get("Estado") or "Sin estado", 0) + 1
    ult7 = sum(1 for r in apl if (_fecha(r.get("Fecha de aplicación", "")) or dt.date.min) > hoy - dt.timedelta(days=7))
    en_proceso = estados.get("Contacto", 0) + estados.get("Prueba", 0)
    con_respuesta = en_proceso + estados.get("Rechazado", 0)
    tasa = f"{round(100 * con_respuesta / len(apl))} %" if apl else "0 %"

    # Solicitudes por semana (lunes), últimas 12 semanas
    lunes = hoy - dt.timedelta(days=hoy.weekday())
    semanas = [lunes - dt.timedelta(weeks=k) for k in range(11, -1, -1)]
    por_semana = {s: 0 for s in semanas}
    for r in apl:
        d = _fecha(r.get("Fecha de aplicación", ""))
        if d:
            s = d - dt.timedelta(days=d.weekday())
            if s in por_semana:
                por_semana[s] += 1

    datos = {
        "generado": dt.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "pausa": config.get("Pausa general", ""),
        "tiles": [
            ["Solicitudes enviadas", len(apl)],
            ["Últimos 7 días", ult7],
            ["En proceso (contacto o prueba)", en_proceso],
            ["Con respuesta", tasa],
            ["Te toca a ti (Por aplicar)", sum(1 for r in por if r.get("Hecho", "").upper() not in ("TRUE", "SÍ", "SI", "X"))],
            ["En la Cola", sum(1 for r in cola if r.get("Estado", "") in ("", "Pendiente"))],
        ],
        "estados": sorted(estados.items(), key=lambda x: -x[1]),
        "semanas": [[s.strftime("%d/%m"), por_semana[s]] for s in semanas],
        "por_aplicar": [r for r in por if r.get("Hecho", "").upper() not in ("TRUE", "SÍ", "SI", "X")],
        "cola": [r for r in cola if r.get("Estado", "") in ("", "Pendiente")],
        "aplicaciones": sorted(apl, key=lambda r: r.get("Fecha de aplicación", ""), reverse=True),
    }
    js = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    salida = os.path.join(DATOS, "dashboard.html")
    with open(salida, "w", encoding="utf-8") as f:
        f.write(HTML.replace("__DATOS__", js))
    print(f"dashboard: {salida}")
    if abrir:
        subprocess.run(["open", salida])


HTML = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="120">
<title>Búsqueda de empleo</title>
<style>
.viz-root{color-scheme:light;--surface-0:#f6f6f4;--surface-1:#ffffff;--border:#e3e3e0;--grid:#ececea;
--text-primary:#191919;--text-secondary:#666666;--series-1:#257de0;--series-1-hover:#1b63b5;--focus:#257de0}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;
--surface-0:#111111;--surface-1:#191919;--border:#2e2e2e;--grid:#262626;--text-primary:#efefef;
--text-secondary:#9c9c9c;--series-1:#338ced;--series-1-hover:#5aa3f2;--focus:#338ced}}
*{box-sizing:border-box}
body{margin:0;font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
.viz-root{background:var(--surface-0);color:var(--text-primary);min-height:100vh}
.wrap{padding:24px;max-width:1200px;margin:0 auto}
h1{font-size:22px;margin:0 0 4px}h2{font-size:16px;margin:0 0 12px}
.sub{color:var(--text-secondary);margin:0 0 20px}
.pausa{display:inline-block;margin-left:8px;padding:2px 8px;border:1px solid var(--border);border-radius:999px;font-size:12px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:16px}
.card{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:16px}
.tile .label{color:var(--text-secondary);font-size:13px}.tile .value{font-size:26px;font-weight:600;margin-top:4px}
.grid2{display:grid;grid-template-columns:2fr 1fr;gap:12px;margin-bottom:16px}
@media (max-width:800px){.grid2{grid-template-columns:1fr}}
.chart{position:relative;height:200px;display:flex;align-items:flex-end;gap:2px;border-bottom:1px solid var(--grid);padding-top:20px}
.col{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:stretch;height:100%;position:relative;outline:none}
.bar{background:var(--series-1);border-radius:4px 4px 0 0;min-height:0;margin:0 3px}
.col:hover .bar,.col:focus .bar{background:var(--series-1-hover)}
.col:focus{box-shadow:0 0 0 2px var(--focus);border-radius:4px}
.xl{display:flex;gap:2px;margin-top:6px}.xl span{flex:1;text-align:center;font-size:11px;color:var(--text-secondary)}
.val{position:absolute;top:-18px;left:0;right:0;text-align:center;font-size:11px;color:var(--text-secondary)}
.tip{position:absolute;pointer-events:none;background:var(--surface-1);border:1px solid var(--border);border-radius:6px;
padding:6px 8px;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.12);display:none;white-space:nowrap;z-index:2}
.tip strong{display:block;font-size:14px}
.estados div{display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid var(--grid)}
.estados div:last-child{border-bottom:0}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--grid);vertical-align:top}
th{color:var(--text-secondary);font-weight:600}
.tabla{overflow-x:auto;margin-bottom:16px}
input[type=search]{width:100%;max-width:320px;padding:6px 10px;border:1px solid var(--border);border-radius:6px;
background:var(--surface-1);color:var(--text-primary);margin-bottom:10px}
a{color:var(--series-1)}
details summary{cursor:pointer;color:var(--text-secondary);font-size:12px;margin-top:8px}
.vacio{color:var(--text-secondary)}
</style></head>
<body class="viz-root"><div class="wrap">
<h1>Búsqueda de empleo</h1>
<p class="sub">Actualizado <span id="gen"></span><span id="pausa"></span>. Se recarga solo cada 2 minutos.</p>
<div class="tiles" id="tiles"></div>
<div class="grid2">
  <div class="card"><h2>Solicitudes por semana</h2>
    <div class="chart" id="chart" role="list" aria-label="Solicitudes por semana, últimas 12 semanas"></div>
    <div class="xl" id="xl"></div><div class="tip" id="tip"></div>
    <details><summary>Ver como tabla</summary><table id="tsem"><thead><tr><th>Semana del</th><th>Solicitudes</th></tr></thead><tbody></tbody></table></details>
  </div>
  <div class="card"><h2>Estado de las solicitudes</h2><div class="estados" id="estados"></div></div>
</div>
<div class="card tabla"><h2>Te toca a ti</h2><div id="por"></div></div>
<div class="card tabla"><h2>En la Cola</h2><div id="cola"></div></div>
<div class="card tabla"><h2>Solicitudes</h2><input type="search" id="q" placeholder="Buscar empresa, rol, estado..." aria-label="Buscar en solicitudes"><div id="apl"></div></div>
</div>
<script id="datos" type="application/json">__DATOS__</script>
<script>
const D = JSON.parse(document.getElementById('datos').textContent);
const $ = id => document.getElementById(id);
const el = (t, txt) => { const e = document.createElement(t); if (txt !== undefined) e.textContent = txt; return e; };
$('gen').textContent = D.generado;
if (String(D.pausa).toUpperCase() === 'TRUE') { const p = el('span', 'Envíos en pausa'); p.className = 'pausa'; $('pausa').append(p); }
for (const [l, v] of D.tiles) { const c = el('div'); c.className = 'card tile'; const a = el('div', l); a.className = 'label'; const b = el('div', String(v)); b.className = 'value'; c.append(a, b); $('tiles').append(c); }
const max = Math.max(1, ...D.semanas.map(s => s[1])); const tip = $('tip');
D.semanas.forEach(([s, n], i) => {
  const col = el('div'); col.className = 'col'; col.tabIndex = 0; col.setAttribute('role', 'listitem');
  col.setAttribute('aria-label', `Semana del ${s}: ${n} solicitudes`);
  const bar = el('div'); bar.className = 'bar'; bar.style.height = (n / max * 100) + '%';
  if (i === D.semanas.length - 1 || n === max && n > 0) { const v = el('div', String(n)); v.className = 'val'; v.style.bottom = `calc(${n / max * 100}% + 2px)`; v.style.top = 'auto'; col.append(v); }
  col.append(bar); $('chart').append(col); $('xl').append(el('span', i % 2 === 1 ? s : ''));
  const show = () => { tip.replaceChildren(el('strong', `${n} solicitudes`), el('span', `Semana del ${s}`)); tip.style.display = 'block';
    const r = col.getBoundingClientRect(), p = $('chart').parentElement.getBoundingClientRect();
    tip.style.left = Math.min(r.left - p.left, p.width - 140) + 'px'; tip.style.top = (r.top - p.top + 10) + 'px'; };
  col.addEventListener('pointerenter', show); col.addEventListener('focus', show);
  col.addEventListener('pointerleave', () => tip.style.display = 'none'); col.addEventListener('blur', () => tip.style.display = 'none');
  const tr = el('tr'); tr.append(el('td', s), el('td', String(n))); $('tsem').tBodies[0].append(tr);
});
if (!D.estados.length) $('estados').append(el('p', 'Todavía no hay solicitudes.'));
for (const [e, n] of D.estados) { const d = el('div'); d.append(el('span', e), el('strong', String(n))); $('estados').append(d); }
function tabla(cont, filas, cols, vacio) {
  cont.replaceChildren();
  if (!filas.length) { const p = el('p', vacio); p.className = 'vacio'; cont.append(p); return; }
  const t = el('table'), h = el('tr'); cols.forEach(c => h.append(el('th', c))); t.append(el('thead')); t.tHead.append(h);
  const b = el('tbody');
  for (const f of filas) { const tr = el('tr'); for (const c of cols) { const td = el('td'); const v = f[c] || '';
      if (c === 'Enlace' && /^https?:\\/\\//.test(v)) { const a = el('a', 'Abrir'); a.href = v; a.target = '_blank'; a.rel = 'noopener'; td.append(a); } else td.textContent = v;
      tr.append(td); } b.append(tr); }
  t.append(b); cont.append(t);
}
tabla($('por'), D.por_aplicar, ['Empresa', 'Rol', 'Ubicación', 'Por qué te toca a ti', 'Qué responder', 'Enlace'], 'Nada pendiente.');
tabla($('cola'), D.cola, ['Empresa', 'Rol', 'Ubicación', 'Fuente', 'Nivel', 'Fecha', 'Enlace'], 'La Cola está vacía.');
const colsA = ['Empresa', 'Rol', 'Estado', 'Fecha de aplicación', 'Canal', 'Ubicación', 'Última novedad', 'Próximo paso', 'Días esperando', 'Enlace'];
const pintar = () => { const q = $('q').value.toLowerCase(); tabla($('apl'), D.aplicaciones.filter(r => !q || Object.values(r).join(' ').toLowerCase().includes(q)), colsA, 'Sin resultados.'); };
$('q').addEventListener('input', pintar); pintar();
</script></body></html>
"""


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "init":
        init()
    elif cmd == "add" and len(a) == 3:
        add(a[1], a[2])
    elif cmd == "set" and len(a) == 5:
        set_(a[1], a[2], a[3], a[4])
    elif cmd == "list" and len(a) in (2, 3):
        list_(a[1], a[2] if len(a) == 3 else None)
    elif cmd == "dashboard":
        dashboard(abrir="--abrir" in a)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
