#!/usr/bin/env python3
"""Lista el correo no deseado de todas las cuentas de la app Mail del Mac.

Solo lectura: no abre, mueve, marca ni borra correos. No filtra por asunto ni
remitente. Oculta los números de 4 o más cifras porque pueden ser códigos.
Las cuentas de "mail.excluir_cuentas" en config.json no se leen nunca.

Requisitos: macOS con la app Mail configurada y Python 3. La primera vez,
macOS pedirá permiso para que la Terminal controle Mail.

Uso: python3 scripts/revisar_no_deseado.py [días]   (35 por defecto)
Termina con código 1 si alguna carpeta o correo no se pudo leer.
"""
import re
import subprocess
import sys

from _config import filtro_applescript_cuentas

DIAS = int(sys.argv[1]) if len(sys.argv) > 1 else 35

SCRIPT = f'''
set out to ""
set cutoff to (current date) - {DIAS} * days
set sep to character id 31
with timeout of 500 seconds
tell application "Mail"
  repeat with acc in {filtro_applescript_cuentas()}
    set an to name of acc
    set found to false
    repeat with mb in mailboxes of acc
      set mn to name of mb
      if mn contains "Junk" or mn contains "Spam" or mn contains "no deseado" or mn contains "Bulk" then
        set found to true
        try
          set ms to (messages of mb whose date received > cutoff)
          set out to out & "BOX" & sep & an & sep & mn & sep & (count of ms) & linefeed
          repeat with m in ms
            try
              set d to (date received of m) as string
              set out to out & "MSG" & sep & an & sep & d & sep & ((read status of m) as string) & sep & (sender of m) & sep & (subject of m) & linefeed
            on error e
              set out to out & "ERR" & sep & an & sep & mn & sep & e & linefeed
            end try
          end repeat
        on error e
          set out to out & "ERR" & sep & an & sep & mn & sep & e & linefeed
        end try
      end if
    end repeat
    if not found then set out to out & "NOBOX" & sep & an & linefeed
  end repeat
end tell
end timeout
return out
'''


def main():
    r = subprocess.run(["osascript", "-"], input=SCRIPT, capture_output=True, text=True)
    if r.returncode != 0:
        print("ERROR: osascript falló:", r.stderr.strip()[:300])
        return 1
    filas = [l.split("\x1f") for l in r.stdout.splitlines() if l.strip()]
    errores = [f for f in filas if f[0] == "ERR"]
    for f in filas:
        if f[0] == "BOX":
            print(f"CARPETA {f[1]} / {f[2]}: {f[3]}")
        elif f[0] == "NOBOX":
            print(f"SIN CARPETA de no deseado: {f[1]}")
    grupos = {}
    total = 0
    for f in filas:
        if f[0] != "MSG" or len(f) < 6:
            continue
        total += 1
        asunto = re.sub(r"\d{4,}", "####", f[5])
        grupos.setdefault((f[1], f[4], asunto), []).append((f[2], f[3]))
    print(f"LEÍDOS {total} correos, {len(grupos)} distintos, {len(errores)} errores\n")
    for (cuenta, remitente, asunto), v in grupos.items():
        veces = f" x{len(v)}" if len(v) > 1 else ""
        sin_leer = " SIN LEER" if any(x[1] == "false" for x in v) else ""
        print(f"{cuenta[:16]} | {v[0][0]}{veces}{sin_leer} | {remitente[:60]} | {asunto[:100]}")
    for f in errores[:10]:
        print("ERROR", " / ".join(f[1:])[:200])
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
