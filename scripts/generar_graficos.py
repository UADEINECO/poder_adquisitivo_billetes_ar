# -*- coding: utf-8 -*-
"""
Poder adquisitivo de los billetes argentinos.

Genera, a partir de docs/poder_adquisitivo_billetes.xlsx:
  1. Un grafico por billete (1000, 2000, 10000, 20000) que muestra la
     perdida de poder de compra desde su emision hasta septiembre de 2026.
     La imagen del billete es el fondo del area POR DEBAJO de la curva:
     a medida que cae el poder de compra se ve cada vez menos billete.
     El billete de 1000 (imagen vertical) se acuesta para que quede legible.
  2. Un grafico de kilos de asado que se pueden comprar por mes con un
     billete de 2000.
  3. Una tabla resumen de la perdida de poder de compra por billete.

Todas las imagenes se exportan a 600 DPI.

Uso:
    python scripts/generar_graficos.py
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patheffects as pe
from matplotlib.path import Path
from PIL import Image

# ----------------------------------------------------------------------------
# Configuracion de rutas (funciona tanto en local como clonado en Colab)
# ----------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
XLSX = os.path.join(ROOT, "docs", "poder_adquisitivo_billetes.xlsx")
IMG_DIR = os.path.join(ROOT, "images")
OUT_DIR = os.path.join(ROOT, "outputs")                       # version normal
OUT_DIR_WM = os.path.join(OUT_DIR, "con_marca_agua")          # version con marca de agua + fuente
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(OUT_DIR_WM, exist_ok=True)

DPI = 600

MARCA_AGUA = "Instituto de economía de UADE (INECO)"
FUENTE_BILLETES = "Fuente: INDEC y BCRA"
FUENTE_ASADO = "Fuente: BCRA e IPCV"

# Denominacion nominal y metadatos de cada billete.
# rotar=True: la imagen viene vertical y hay que acostarla (caso billete_1000).
BILLETES = {
    "billete_1000":  {"denom": 1000,  "img": "billete_1000.jpg",  "emision": "12/2017", "color": "#1f6f54", "rotar": True},
    "billete_2000":  {"denom": 2000,  "img": "billete_2000.jpg",  "emision": "05/2023", "color": "#b0341d", "rotar": False},
    "billete_10000": {"denom": 10000, "img": "billete_10000.jpg", "emision": "05/2024", "color": "#8a6d1f", "rotar": False},
    "billete_20000": {"denom": 20000, "img": "billete_20000.jpg", "emision": "11/2024", "color": "#6a2f7a", "rotar": False},
}

MESES_ES = {1: "ene", 2: "feb", 3: "mar", 4: "abr", 5: "may", 6: "jun",
            7: "jul", 8: "ago", 9: "sep", 10: "oct", 11: "nov", 12: "dic"}


def fmt_fecha(ts):
    return f"{MESES_ES[ts.month]}-{str(ts.year)[2:]}"


def cargar_datos():
    df = pd.read_excel(XLSX, sheet_name="billetes_IPC")
    df["fecha"] = pd.to_datetime(df["fecha"])
    return df


def aplicar_marca_agua(fig, ax, fuente):
    """Agrega la marca de agua de INECO (diagonal, semitransparente) y la fuente."""
    ax.text(
        0.5, 0.5, MARCA_AGUA, transform=ax.transAxes,
        fontsize=26, color="#555555", alpha=0.28, rotation=25,
        ha="center", va="center", zorder=20, fontweight="bold",
        path_effects=[pe.Stroke(linewidth=2.5, foreground="white"), pe.Normal()],
    )
    fig.text(0.99, 0.01, fuente, ha="right", va="bottom",
             fontsize=8, color="#888888")


# ----------------------------------------------------------------------------
# 1) Graficos de billetes: la imagen del billete es el fondo del area BAJO la
#    curva; a medida que cae el poder de compra, se ve cada vez menos billete.
# ----------------------------------------------------------------------------
def grafico_billete(df, key, out_dir=OUT_DIR, marca_agua=False, fuente=None):
    meta = BILLETES[key]
    denom = meta["denom"]
    color = meta["color"]

    sub = df[["fecha", key]].dropna().reset_index(drop=True)
    fechas = sub["fecha"]
    valor = sub[key].astype(float)               # poder de compra en pesos de emision
    pct = valor / denom * 100.0                  # % del poder de compra original

    perdida = 100.0 - pct.iloc[-1]
    equiv = valor.iloc[-1]

    # Imagen del billete (acostada si viene vertical)
    im = Image.open(os.path.join(IMG_DIR, meta["img"])).convert("RGB")
    if meta.get("rotar"):
        im = im.transpose(Image.ROTATE_270)      # billete_1000: pasa a horizontal (queda legible)
    arr = np.asarray(im)

    fig, ax = plt.subplots(figsize=(11, 6.2))
    YMAX = 108
    ax.set_ylim(0, YMAX)

    xnum = mdates.date2num(fechas)
    x0, x1 = xnum[0], xnum[-1]

    # Fondo del billete: ocupa todo el rectangulo del grafico...
    img_artist = ax.imshow(
        arr, extent=[x0, x1, 0, YMAX], aspect="auto",
        origin="upper", zorder=1, interpolation="bilinear",
    )
    # ...y se recorta al area por debajo de la curva de poder de compra.
    verts = [(x0, 0)] + list(zip(xnum, pct)) + [(x1, 0)]
    img_artist.set_clip_path(Path(verts), ax.transData)

    # Zona "perdida" (por encima de la curva): velo blanco suave para resaltar
    ax.fill_between(fechas, pct, YMAX, color="white", alpha=0.55, zorder=2, lw=0)

    # Linea de poder de compra (con contorno claro para que resalte sobre el billete)
    ax.plot(fechas, pct, color=color, lw=3.0, zorder=5,
            path_effects=[pe.Stroke(linewidth=5.0, foreground="white"), pe.Normal()])

    # Puntos de referencia: emision y septiembre 2026
    ax.scatter([fechas.iloc[0]], [pct.iloc[0]], s=55, color=color, zorder=6,
               edgecolor="white", linewidth=1.4)
    ax.scatter([fechas.iloc[-1]], [pct.iloc[-1]], s=65, color=color, zorder=6,
               edgecolor="white", linewidth=1.4)

    txt = ax.annotate(
        f"sep-26\nConserva {pct.iloc[-1]:.1f}%\n(equivale a ${equiv:,.0f})".replace(",", "."),
        xy=(fechas.iloc[-1], pct.iloc[-1]), xytext=(-14, 46),
        textcoords="offset points", fontsize=10, color=color,
        ha="right", va="bottom", fontweight="bold", zorder=7,
        arrowprops=dict(arrowstyle="->", color=color, lw=1.4),
        bbox=dict(boxstyle="round,pad=0.45", fc="white", ec=color, alpha=0.95),
    )

    # Estetica (sin titulo, sin subtitulo, sin leyenda de fuente)
    ax.set_ylabel("Poder de compra (% del valor de emision)", fontsize=11)
    ax.set_xlim(x0, x1)
    # Fechas a 45 grados. El billete de 1000 (muchos meses) etiqueta cada 3 meses.
    intervalo = 3 if key == "billete_1000" else 1
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=intervalo))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%y"))
    fs = 6.5 if len(sub) > 30 else 8
    for lbl in ax.get_xticklabels():
        lbl.set_rotation(45)
        lbl.set_ha("right")
        lbl.set_fontsize(fs)
    ax.set_axisbelow(False)
    ax.grid(axis="y", ls="--", alpha=0.25, color="#555555", zorder=3)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    if marca_agua:
        aplicar_marca_agua(fig, ax, fuente or FUENTE_BILLETES)

    fig.tight_layout()
    out = os.path.join(out_dir, f"{key}_poder_compra.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out, perdida, equiv


# ----------------------------------------------------------------------------
# 2) Kg de asado por un billete de 2000
# ----------------------------------------------------------------------------
def fmt_asado(kg_val):
    """Etiqueta de cantidad de asado: kilos con coma si >= 1 kg, gramos si < 1 kg."""
    if kg_val >= 1:
        return f"{kg_val:.1f} kg".replace(".", ",")
    return f"{kg_val * 1000:.0f} gramos"


def grafico_asado(df, out_dir=OUT_DIR, marca_agua=False, fuente=None):
    sub = df[["fecha", "kg_asado_2000"]].dropna().reset_index(drop=True)
    fechas = sub["fecha"]
    kg = sub["kg_asado_2000"].astype(float)
    color = BILLETES["billete_2000"]["color"]

    n = len(sub)
    x = np.arange(n)                              # barras equiespaciadas

    fig, ax = plt.subplots(figsize=(12, 6.4))
    ax.bar(x, kg, width=0.8, color=color, edgecolor="white", linewidth=0.3, zorder=3)

    # Etiqueta de kg comprados cada 3 meses (kilos con coma o gramos)
    for j in range(0, n, 3):
        ax.annotate(
            fmt_asado(kg.iloc[j]),
            xy=(x[j], kg.iloc[j]), xytext=(0, 5), textcoords="offset points",
            ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=color,
            zorder=6,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85),
        )

    # Sin titulo, sin subtitulo, sin leyenda de fuente
    ax.set_ylabel("Kilos de asado por $2.000", fontsize=11)
    ax.set_ylim(0, kg.max() * 1.15)
    ax.set_xlim(-0.7, n - 0.3)
    # Todas las fechas (mensuales) a 45 grados
    ax.set_xticks(x)
    ax.set_xticklabels([f"{MESES_ES[f.month]}-{str(f.year)[2:]}" for f in fechas],
                       rotation=45, ha="right", fontsize=6.5)
    ax.grid(axis="y", ls="--", alpha=0.35, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    if marca_agua:
        aplicar_marca_agua(fig, ax, fuente or FUENTE_ASADO)

    fig.tight_layout()
    out = os.path.join(out_dir, "kg_asado_billete_2000.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


# ----------------------------------------------------------------------------
# 3) Tabla resumen
# ----------------------------------------------------------------------------
def tabla_resumen(df, out_dir=OUT_DIR, marca_agua=False, fuente=None):
    filas = []
    for key, meta in BILLETES.items():
        sub = df[["fecha", key]].dropna().reset_index(drop=True)
        denom = meta["denom"]
        valor_fin = float(sub[key].iloc[-1])
        pct_fin = valor_fin / denom * 100.0
        perdida = 100.0 - pct_fin
        filas.append({
            "Billete": f"${denom:,.0f}".replace(",", "."),
            "Emision": meta["emision"],
            "Poder de compra sep-26 (%)": round(pct_fin, 1),
            "Perdida acumulada (%)": round(perdida, 1),
            "Denominacion equivalente sep-26": f"${valor_fin:,.0f}".replace(",", "."),
        })
    tabla = pd.DataFrame(filas)
    out_csv = os.path.join(out_dir, "resumen_poder_compra.csv")
    tabla.to_csv(out_csv, index=False, encoding="utf-8-sig")

    # Version imagen de la tabla (encabezados cortos, multilinea, para que no se solapen)
    encabezados = ["Billete", "Emision", "Poder de compra\nsep-26 (%)",
                   "Perdida\nacumulada (%)", "Equivale a\n(sep-26)"]
    col_widths = [0.15, 0.15, 0.24, 0.22, 0.24]
    fig, ax = plt.subplots(figsize=(11, 2.8))
    ax.axis("off")
    t = ax.table(cellText=tabla.values, colLabels=encabezados,
                 colWidths=col_widths, cellLoc="center", loc="center")
    t.auto_set_font_size(False)
    t.set_fontsize(11)
    t.scale(1, 2.4)
    for (r, c), cell in t.get_celld().items():
        cell.set_edgecolor("#dddddd")
        if r == 0:
            cell.set_facecolor("#2f3e46")
            cell.set_text_props(color="white", fontweight="bold")
            cell.set_height(cell.get_height() * 1.25)
        elif r % 2 == 0:
            cell.set_facecolor("#f4f4f4")
    ax.set_title("Resumen: perdida de poder de compra por billete (sep-2026)",
                 fontsize=14, fontweight="bold", pad=12)
    if marca_agua:
        aplicar_marca_agua(fig, ax, fuente or FUENTE_BILLETES)
    out_png = os.path.join(out_dir, "resumen_poder_compra.png")
    fig.savefig(out_png, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return tabla, out_csv, out_png


# ----------------------------------------------------------------------------
# 4) Exportacion a Excel con todo el detalle (para redactar el informe)
# ----------------------------------------------------------------------------
def exportar_excel(df, out_dir=OUT_DIR):
    """Genera un Excel con: Notas, Resumen_billetes, Datos_mensuales y Asado_2000."""
    from openpyxl.styles import Font, Alignment, PatternFill

    d = df.copy()
    d["fecha"] = pd.to_datetime(d["fecha"])
    ipc_final = float(d["IPC"].iloc[-1])

    # --- Datos mensuales (serie completa enriquecida) ---
    dm = pd.DataFrame({
        "Fecha": d["fecha"].dt.strftime("%Y-%m"),
        "IPC": d["IPC"].round(2),
        "Inflacion mensual (%)": (d["IPC"].pct_change() * 100).round(2),
    })
    for key, meta in BILLETES.items():
        et = f"${meta['denom']:,.0f}".replace(",", ".")
        dm[f"{et} - poder compra ($ emision)"] = d[key].round(2)
        dm[f"{et} - poder compra (%)"] = (d[key] / meta["denom"] * 100).round(1)
    dm["Precio asado ($/kg)"] = d["precio_asado"].round(2)
    dm["Asado por $2.000 (kg)"] = d["kg_asado_2000"].round(3)

    # --- Resumen de resultados por billete ---
    filas = []
    for key, meta in BILLETES.items():
        sub = d[["fecha", "IPC", key]].dropna().reset_index(drop=True)
        denom = meta["denom"]
        ipc_emision = float(sub["IPC"].iloc[0])
        valor_fin = float(sub[key].iloc[-1])
        pct = valor_fin / denom * 100.0
        filas.append({
            "Billete": f"${denom:,.0f}".replace(",", "."),
            "Emision": meta["emision"],
            "Meses en circulacion": len(sub) - 1,
            "Valor nominal ($)": denom,
            "Poder de compra sep-26 ($ de emision)": round(valor_fin, 2),
            "Poder de compra conservado (%)": round(pct, 1),
            "Perdida de poder de compra (%)": round(100 - pct, 1),
            "Inflacion acumulada desde emision (%)": round((ipc_final / ipc_emision - 1) * 100, 1),
            "Denominacion equivalente sep-26 ($)": round(valor_fin, 0),
        })
    resumen = pd.DataFrame(filas)

    # --- Detalle del asado ---
    a = d[["fecha", "precio_asado", "kg_asado_2000"]].dropna().reset_index(drop=True)
    asado = pd.DataFrame({
        "Fecha": a["fecha"].dt.strftime("%Y-%m"),
        "Precio asado ($/kg)": a["precio_asado"].round(2),
        "Asado por $2.000 (kg)": a["kg_asado_2000"].round(3),
        "Asado por $2.000 (gramos)": (a["kg_asado_2000"] * 1000).round(0),
        "Variacion mensual (%)": (a["kg_asado_2000"].pct_change() * 100).round(2),
        "Indice (may-23 = 100)": (a["kg_asado_2000"] / a["kg_asado_2000"].iloc[0] * 100).round(1),
    })

    # --- Notas / metodologia ---
    notas = pd.DataFrame({
        "Concepto": [
            "Titulo", "Objetivo", "Periodo", "Deflactor / Fuente IPC",
            "Emisor de billetes", "Fuente asado",
            "Poder de compra ($ de emision)", "Poder de compra conservado (%)",
            "Perdida de poder de compra (%)", "Denominacion equivalente",
            "Inflacion acumulada desde emision (%)", "Asado por $2.000",
            "Generado por", "Nota",
        ],
        "Detalle": [
            "Poder adquisitivo de los billetes argentinos ($1.000, $2.000, $10.000 y $20.000)",
            "Medir la perdida de poder de compra de cada billete desde su emision hasta sep-2026",
            "12/2017 a 09/2026 (mensual)",
            "Indice de Precios al Consumidor (IPC) - INDEC",
            "Banco Central de la Republica Argentina (BCRA)",
            "BCRA e IPCV",
            "Valor real del billete en cada mes expresado en pesos del mes de emision = denominacion x IPC_emision / IPC_mes",
            "Poder de compra / denominacion nominal x 100 (100% al emitirse)",
            "100% - poder de compra conservado",
            "Lo que 'realmente vale' hoy el billete, medido en pesos de su emision (= poder de compra sep-26)",
            "IPC_sep2026 / IPC_emision - 1",
            "Kilos de asado que se compran con $2.000 en el mes = 2.000 / precio del asado",
            "Instituto de economia de UADE (INECO)",
            "Todas las cifras estan deflactadas por IPC. Elaboracion propia.",
        ],
    })

    out = os.path.join(out_dir, "analisis_poder_compra.xlsx")
    with pd.ExcelWriter(out, engine="openpyxl") as xl:
        notas.to_excel(xl, sheet_name="Notas", index=False)
        resumen.to_excel(xl, sheet_name="Resumen_billetes", index=False)
        dm.to_excel(xl, sheet_name="Datos_mensuales", index=False)
        asado.to_excel(xl, sheet_name="Asado_2000", index=False)

        # Formato: encabezado, freeze panes y ancho de columnas
        head_fill = PatternFill("solid", fgColor="2F3E46")
        head_font = Font(bold=True, color="FFFFFF")
        for ws in xl.book.worksheets:
            for cell in ws[1]:
                cell.font = head_font
                cell.fill = head_fill
                cell.alignment = Alignment(horizontal="center", vertical="center",
                                           wrap_text=True)
            ws.row_dimensions[1].height = 32
            ws.freeze_panes = "A2"
            for col in ws.columns:
                letter = col[0].column_letter
                largo = max((len(str(c.value)) for c in col if c.value is not None),
                            default=10)
                ws.column_dimensions[letter].width = min(max(largo + 2, 11), 44)
    return out


def generar_todo(df, out_dir, marca_agua):
    """Genera los 6 outputs (4 billetes + asado + tabla) en out_dir."""
    outs = []
    for key in BILLETES:
        out, perdida, equiv = grafico_billete(
            df, key, out_dir=out_dir, marca_agua=marca_agua, fuente=FUENTE_BILLETES)
        outs.append(out)
    outs.append(grafico_asado(
        df, out_dir=out_dir, marca_agua=marca_agua, fuente=FUENTE_ASADO))
    tabla, out_csv, out_png = tabla_resumen(
        df, out_dir=out_dir, marca_agua=marca_agua, fuente=FUENTE_BILLETES)
    outs.extend([out_csv, out_png])
    return outs, tabla


def main():
    df = cargar_datos()
    print("== Version normal ->", OUT_DIR)
    outs, tabla = generar_todo(df, OUT_DIR, marca_agua=False)
    for o in outs:
        print("  ", os.path.basename(o))
    print(tabla.to_string(index=False))
    print("\n== Version con marca de agua (INECO) + fuentes ->", OUT_DIR_WM)
    outs_wm, _ = generar_todo(df, OUT_DIR_WM, marca_agua=True)
    for o in outs_wm:
        print("  ", os.path.basename(o))
    print("\n== Excel con todo el detalle ->", OUT_DIR)
    print("  ", os.path.basename(exportar_excel(df, OUT_DIR)))
    print("\nListo.")


if __name__ == "__main__":
    main()
