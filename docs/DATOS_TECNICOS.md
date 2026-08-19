# Datos técnicos

## Fuente de datos

Archivo: `docs/poder_adquisitivo_billetes.xlsx`, hoja **`billetes_IPC`**.
Frecuencia mensual, período **12/2017 → 09/2026** (106 filas).

### Columnas

| Columna | Descripción |
|---|---|
| `fecha` | Primer día de cada mes (mensual). |
| `IPC` | Índice de Precios al Consumidor (INDEC), base según serie del archivo. |
| `billete_1000` | Poder de compra del billete de \$1.000 en pesos de su emisión (12/2017 = 1000). |
| `billete_2000` | Poder de compra del billete de \$2.000 en pesos de su emisión (05/2023 = 2000). |
| `billete_10000` | Poder de compra del billete de \$10.000 en pesos de su emisión (05/2024 = 10000). |
| `billete_20000` | Poder de compra del billete de \$20.000 en pesos de su emisión (11/2024 = 20000). |
| `kg_asado_2000` | Kilos de asado que compra \$2.000 en el mes = `2000 / precio_asado`. |
| `precio_asado` | Precio del asado por kg en el mes. |

Cada serie `billete_*` arranca en su valor nominal en el mes de emisión y desciende deflactada por IPC. `None`/vacío antes de la emisión de ese billete.

## Metodología

- **Poder de compra (%)** = `valor_deflactado / denominación_nominal × 100`.
  Arranca en 100% en la emisión.
- **Pérdida acumulada (%)** = `100 − poder_de_compra_final`.
- **Denominación equivalente hoy** = valor deflactado a septiembre 2026 (en pesos de emisión). Es lo que "realmente vale" el billete hoy medido en la moneda de su lanzamiento.

### Resultados (sep-2026)

| Billete | Poder de compra | Pérdida | Equivale a |
|--------:|:---------------:|:-------:|:----------:|
| \$1.000  | 1,0 %  | 99,0 % | \$10 |
| \$2.000  | 12,9 % | 87,1 % | \$258 |
| \$10.000 | 48,6 % | 51,4 % | \$4.857 |
| \$20.000 | 59,9 % | 40,1 % | \$11.982 |

Asado con \$2.000: de **1,067 kg** (may-23) a **0,106 kg** (sep-26) → −90,1%.

## Implementación

- **`scripts/generar_graficos.py`**: fuente única de la lógica. Funciones:
  - `cargar_datos()` — lee el Excel a un `DataFrame`.
  - `grafico_billete(df, key)` — gráfico de poder de compra donde la **imagen del billete es el fondo del área por debajo de la curva**; a medida que cae el poder de compra se ve cada vez menos billete. El billete de \$1.000 (imagen vertical) se acuesta con `ROTATE_270` para que quede legible.
  - `grafico_asado(df)` — **gráfico de barras verticales** de kg de asado por \$2.000; etiqueta cada 3 meses con la cantidad (helper `fmt_asado`: kilos con coma si ≥ 1 kg, gramos si < 1 kg).
  - `tabla_resumen(df)` — DataFrame + CSV + imagen de la tabla.
  - `exportar_excel(df)` — Excel `analisis_poder_compra.xlsx` con 4 hojas: **Notas** (metodología y fuentes), **Resumen_billetes** (resultados por billete, incluye meses en circulación e inflación acumulada desde emisión), **Datos_mensuales** (serie completa: IPC, inflación mensual, poder de compra en \$ y % de cada billete, precio y kg de asado) y **Asado_2000** (precio, kg, gramos, variación mensual e índice base may-23=100).
- **`notebooks/poder_adquisitivo_billetes.ipynb`**: clona el repo, instala dependencias e **importa** el script (no duplica lógica) para que notebook y repo no se desincronicen.

### Detalles de graficado

- Motor: `matplotlib` (+ `PIL`/`Pillow` para las imágenes, `pandas`/`openpyxl` para datos).
- La imagen del billete se dibuja con `imshow` ocupando todo el rectángulo del gráfico (`extent=[x0, x1, 0, 108]`, `aspect="auto"`) y luego se **recorta al área bajo la curva** con `set_clip_path` usando un `Path` cuyos vértices son la baseline + la curva de poder de compra. Así solo se ve billete por debajo de la línea.
- El billete de \$1.000 viene vertical y se rota con `Image.ROTATE_270` para dejarlo horizontal y legible (marca `"rotar": True` en `BILLETES`).
- La línea de poder de compra lleva un contorno blanco (`path_effects`) para resaltar sobre la imagen.
- **Estilo común a todos los gráficos**: sin título ni subtítulo ni leyenda de fuente; eje X con las fechas rotadas a **45°**. El eje muestra **todos los meses** salvo el billete de \$1.000 (106 meses) que etiqueta **cada 3 meses** (`intervalo = 3 if key == "billete_1000" else 1`).
- **Doble exportación**: `generar_todo(df, out_dir, marca_agua)` genera los 6 outputs en `out_dir`. `main()` la llama dos veces: versión normal (`outputs/`) y versión con marca de agua (`outputs/con_marca_agua/`). El helper `aplicar_marca_agua` agrega la marca diagonal semitransparente "Instituto de economía de UADE (INECO)" y la fuente (`FUENTE_BILLETES = "INDEC y BCRA"`, `FUENTE_ASADO = "BCRA e IPCV"`).
- **Exportación: 600 DPI** (`DPI = 600` en el script), `bbox_inches="tight"`, fondo blanco.

## Salidas

Cada set se genera dos veces: **normal** en `outputs/` y **con marca de agua + fuentes** en `outputs/con_marca_agua/`.

- `billete_1000_poder_compra.png`, `billete_2000_poder_compra.png`, `billete_10000_poder_compra.png`, `billete_20000_poder_compra.png`
- `kg_asado_billete_2000.png`
- `resumen_poder_compra.png` y `resumen_poder_compra.csv`

## Dependencias

`pandas`, `openpyxl`, `matplotlib`, `pillow`. En Colab se instalan automáticamente en la primera celda.

## Reproducir

```bash
python scripts/generar_graficos.py   # regenera todo en outputs/ a 600 DPI
```
