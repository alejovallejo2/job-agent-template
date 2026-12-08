# Plantilla del tracker

## Opción local (sin Google Sheets)
```bash
python3 scripts/tracker_local.py init
python3 scripts/tracker_local.py dashboard --abrir
```
Crea `datos/` con las cuatro pestañas en CSV (no se sube a GitHub) y abre el dashboard en el navegador. El agente lo actualiza cada vez que cambia algo y la página se recarga sola. Pon `Tipo: local` en `perfil.md`.

## Opción Google Sheets

1. Crea un Google Sheet nuevo con cuatro pestañas: `Aplicaciones`, `Por aplicar`, `Cola` y `Config`.
2. Importa cada CSV en su pestaña (Archivo > Importar > Subir > "Reemplazar la hoja actual").
3. En `Aplicaciones`, la columna "Días esperando" (J) puede llevar en J2 una fórmula como:
   `=ARRAYFORMULA(IF(A2:A="",,IF(C2:C="Rechazado",,TODAY()-DATEVALUE(D2:D))))`
4. En `Por aplicar` (columna Hecho) y `Cola` (columna Aprobar), aplica validación de casilla de verificación.
5. Copia el ID del Sheet (lo que va entre `/d/` y `/edit` en la URL) en `perfil.md`.
