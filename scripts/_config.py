"""Lee config.json (tu copia privada) o, si no existe, config.example.json."""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cargar():
    for nombre in ("config.json", "config.example.json"):
        ruta = os.path.join(RAIZ, nombre)
        if os.path.exists(ruta):
            with open(ruta, encoding="utf-8") as f:
                return json.load(f)
    return {}


def cuentas_excluidas():
    """Cuentas de la app Mail que el agente no debe leer nunca."""
    return [c for c in cargar().get("mail", {}).get("excluir_cuentas", []) if c]


def filtro_applescript_cuentas():
    """Devuelve la condición AppleScript para saltar las cuentas excluidas."""
    excl = cuentas_excluidas()
    if not excl:
        return "accounts"
    conds = " and ".join(f'name is not "{c}"' for c in excl)
    return f"(accounts whose {conds})"
