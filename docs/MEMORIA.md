# Memoria del proyecto

Registro de decisiones y estado. Última actualización: **2026-08-19**.

## Estado actual

✅ **Completo y funcional.** El notebook corre end-to-end (validado con `nbclient`) y genera los 6 gráficos/tablas. README con badge de Colab operativo.

## Qué se construyó

- `scripts/generar_graficos.py` — lógica única de análisis y graficado (4 billetes + asado + tabla resumen), export a 600 DPI.
- `notebooks/poder_adquisitivo_billetes.ipynb` — notebook Colab que clona el repo, instala dependencias e importa el script.
- `README.md` — badge de Colab, tabla resumen y gráficos embebidos.
- `docs/CONTEXTO.md`, `docs/DATOS_TECNICOS.md`, `docs/MEMORIA.md` — documentación.
- `outputs/` — PNGs (600 DPI) + CSV generados, versionados para que se vean en el README.

## Decisiones de diseño

1. **Billete como fondo del área bajo la curva** (v2, pedido del usuario): la imagen del billete se dibuja de fondo y se **recorta al área por debajo de la curva** de poder de compra (`imshow` + `set_clip_path`). A medida que cae la curva se ve cada vez menos billete → representa lo que se va perdiendo. El billete de \$1.000 (imagen vertical) se **acuesta** con `ROTATE_270` para que quede legible. _(La versión previa colocaba copias del billete achicándose sobre la curva; se reemplazó por este enfoque.)_
2. **Fuente única de lógica**: el notebook importa `scripts/generar_graficos.py` en vez de duplicar código → evita desincronización entre lo que se ve en Colab y lo que corre en local.
3. **Colab clona el repo**: la primera celda hace `git clone --depth 1` para traer datos e imágenes; en local detecta que ya está dentro del repo y no clona.
4. **Se etiqueta la emisión vía subtítulo** (no como anotación sobre el billete) para evitar que el texto se solape con la imagen del billete ancho.
5. **Tabla como imagen**: encabezados multilínea y anchos de columna fijos para que no se solapen a 600 DPI.
6. **`outputs/` se versiona** (los PNG) para que el README los muestre; los ZIP se ignoran en `.gitignore`.

## Datos clave (sep-2026)

- \$1.000 → perdió 99,0% (equivale a \$10).
- \$2.000 → perdió 87,1% (equivale a \$258).
- \$10.000 → perdió 51,4% (equivale a \$4.857).
- \$20.000 → perdió 40,1% (equivale a \$11.982).
- Asado con \$2.000: 1,067 kg → 0,106 kg (−90,1%).

## Posibles mejoras futuras

- Actualizar el Excel con nuevos meses de IPC y volver a correr `generar_graficos.py`.
- Agregar el billete de \$100 (imagen disponible en `images/`) si se suma su serie al Excel.
- Versión animada (GIF) del billete achicándose mes a mes.
- Anotar hitos de inflación relevantes sobre las curvas.

## Cómo retomar

1. Editar datos en `docs/poder_adquisitivo_billetes.xlsx` (hoja `billetes_IPC`).
2. `python scripts/generar_graficos.py` para regenerar `outputs/` a 600 DPI.
3. Commit + push. El README y el Colab quedan actualizados automáticamente.
