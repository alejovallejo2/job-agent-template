#!/usr/bin/env python3
"""Marca como leídos los rechazos y los "gracias por aplicar" que no traen tarea.

Pensado para que el agente deje la bandeja limpia sin perder nada importante:
primero enseña lo que encuentra (sin tocar nada), con un extracto del cuerpo y
un aviso si el texto parece pedir algo; solo con --apply lo marca como leído.

Uso:
  python3 scripts/marcar_leido.py [--dias 7] [--apply] "cuenta::remitente::asunto" ...

- cuenta, remitente y asunto son fragmentos de texto (contiene). El asunto puede ir vacío.
- Solo toca la bandeja de entrada (y "Otros correos"). Nunca borra, mueve ni responde.
- Las cuentas de "mail.excluir_cuentas" en config.json no se leen nunca.
"""
import re
import subprocess
import sys

from _config import cuentas_excluidas, filtro_applescript_cuentas

TAREA = re.compile(
    r"assessment|evaluaci[oó]n|prueba|\btest\b|video|v[ií]deo|perfil|profile|complet|"
    r"privacidad|privacy|consent|lopd|formulario|questionnaire|cuestionario|schedule|"
    r"agenda|entrevista|interview|next step|siguiente paso|pr[oó]ximo paso|verif|"
    r"confirm your|confirma tu|haz clic|click here|deadline|plazo",
    re.I,
)


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def run(cuenta, remitente, asunto, dias, apply):
    if any(cuenta and cuenta.lower() in c.lower() for c in cuentas_excluidas()):
        print("RECHAZADO: esa cuenta está excluida en config.json")
        return 0
    cond = f'date received > cutoff and read status is false and sender contains "{esc(remitente)}"'
    if asunto:
        cond += f' and subject contains "{esc(asunto)}"'
    accion = "set read status of m to true" if apply else ""
    script = f'''
set out to ""
set cutoff to (current date) - {dias} * days
set sep to character id 31
set rs to character id 30
with timeout of 300 seconds
tell application "Mail"
  repeat with acc in {filtro_applescript_cuentas()}
    if name of acc contains "{esc(cuenta)}" then
    set an to name of acc
    repeat with mb in mailboxes of acc
      set mn to name of mb
      if mn is "INBOX" or mn is "Inbox" or mn contains "Bandeja de entrada" or mn contains "Otros" then
        try
          set ms to (messages of mb whose {cond})
          repeat with m in ms
            set c to ""
            try
              set c to content of m
            end try
            if (length of c) > 1500 then set c to text 1 thru 1500 of c
            set out to out & an & sep & ((date received of m) as string) & sep & (sender of m) & sep & (subject of m) & sep & c & rs
            {accion}
          end repeat
        on error e
          set out to out & "ERR" & sep & an & sep & mn & sep & e & rs
        end try
      end if
    end repeat
    end if
  end repeat
end tell
end timeout
return out
'''
    r = subprocess.run(["osascript", "-"], input=script, capture_output=True, text=True)
    if r.returncode != 0:
        print("ERROR", r.stderr[:300])
        return 0
    n = 0
    for rec in r.stdout.split("\x1e"):
        f = rec.strip("\n").split("\x1f")
        if len(f) < 5:
            if f and f[0] == "ERR":
                print("ERR", f[1:])
            continue
        n += 1
        cuerpo = re.sub(r"https?://\S+", "[enlace]", f[4])
        cuerpo = re.sub(r"\d{4,}", "####", cuerpo)
        cuerpo = re.sub(r"\s+", " ", cuerpo).strip()
        pide = sorted(set(x.lower() for x in TAREA.findall(cuerpo + " " + f[3])))
        print(("MARCADO " if apply else "SIN LEER ") + f"{f[0][:14]} | {f[1][-28:]} | {f[2][:45]} | {re.sub(r'[0-9]{4,}', '####', f[3])[:90]}")
        if not apply:
            print("   AVISO, puede pedir algo:" if pide else "   sin palabras de tarea", ", ".join(pide))
            print("   " + cuerpo[:420])
    return n


def main():
    args = sys.argv[1:]
    apply = "--apply" in args
    dias = 7.0
    if "--dias" in args:
        dias = float(args[args.index("--dias") + 1])
    reglas = [a for a in args if "::" in a]
    if not reglas:
        print(__doc__)
        sys.exit(1)
    total = 0
    for regla in reglas:
        p = (regla.split("::") + ["", ""])[:3]
        print(f"== {p[0]} / {p[1]} / {p[2] or '(cualquier asunto)'}")
        total += run(p[0], p[1], p[2], dias, apply)
    print(("Marcados como leídos: " if apply else "Encontrados sin leer: ") + str(total))


if __name__ == "__main__":
    main()
