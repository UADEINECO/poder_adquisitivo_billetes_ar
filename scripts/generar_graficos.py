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
OUT_DIR = os.path.join(ROOT, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

DPI = 600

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


# ----------------------------------------------------------------------------
# 1) Graficos de billetes: la imagen del billete es el fondo del area BAJO la
#    curva; a medida que cae el poder de compra, se ve cada vez menos billete.
# ----------------------------------------------------------------------------
def grafico_billete(df, key):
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

    # Estetica
    titulo = key.replace("billete_", "Billete de $")
    ax.set_title(
        f"{titulo}: perdida de poder de compra",
        fontsize=17, fontweight="bold", color="#222222", pad=16, loc="left",
    )
    ax.text(
        0.0, 1.005,
        f"Desde su emision ({meta['emision']}) hasta sep-2026 perdio "
        f"{perdida:.1f}% de su poder de compra",
        transform=ax.transAxes, fontsize=11, color="#666666", va="bottom",
    )
    ax.set_ylabel("Poder de compra (% del valor de emision)", fontsize=11)
    ax.set_xlim(x0, x1)
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%y"))
    ax.set_axisbelow(False)
    ax.grid(axis="y", ls="--", alpha=0.25, color="#555555", zorder=3)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.99, 0.01, "Fuente: elaboracion propia en base a IPC (INDEC)",
             ha="right", va="bottom", fontsize=8, color="#999999")

    fig.tight_layout()
    out = os.path.join(OUT_DIR, f"{key}_poder_compra.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out, perdida, equiv


# ----------------------------------------------------------------------------
# 2) Kg de asado por un billete de 2000
# ----------------------------------------------------------------------------
def grafico_asado(df):
    sub = df[["fecha", "kg_asado_2000"]].dropna().reset_index(drop=True)
    fechas = sub["fecha"]
    kg = sub["kg_asado_2000"].astype(float)
    color = BILLETES["billete_2000"]["color"]

    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.fill_between(fechas, kg, color=color, alpha=0.12)
    ax.plot(fechas, kg, color=color, lw=2.6, marker="o", ms=4)

    for j in (0, len(sub) - 1):
        ax.annotate(
            f"{kg.iloc[j]:.3f} kg",
            xy=(fechas.iloc[j], kg.iloc[j]),
            xytext=(0, 12), textcoords="offset points",
            ha="center", fontsize=10, fontweight="bold", color=color,
        )

    caida = 100 * (1 - kg.iloc[-1] / kg.iloc[0])
    ax.set_title("Cuanto asado compra un billete de $2.000",
                 fontsize=17, fontweight="bold", color="#222222", pad=16, loc="left")
    ax.text(0.0, 1.005,
            f"De {kg.iloc[0]:.3f} kg (may-23) a {kg.iloc[-1]:.3f} kg (sep-26): "
            f"-{caida:.1f}%",
            transform=ax.transAxes, fontsize=11, color="#666666", va="bottom")
    ax.set_ylabel("Kilos de asado por $2.000", fontsize=11)
    ax.set_ylim(0, kg.max() * 1.18)
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%y"))
    ax.grid(axis="y", ls="--", alpha=0.35)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.99, 0.01, "Fuente: elaboracion propia en base a precio del asado (kg)",
             ha="right", va="bottom", fontsize=8, color="#999999")

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "kg_asado_billete_2000.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


# ----------------------------------------------------------------------------
# 3) Tabla resumen
# ----------------------------------------------------------------------------
def tabla_resumen(df):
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
    out_csv = os.path.join(OUT_DIR, "resumen_poder_compra.csv")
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
    out_png = os.path.join(OUT_DIR, "resumen_poder_compra.png")
    fig.savefig(out_png, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return tabla, out_csv, out_png


def main():
    df = cargar_datos()
    print("Generando graficos de billetes...")
    for key in BILLETES:
        out, perdida, equiv = grafico_billete(df, key)
        print(f"  {key}: perdida {perdida:.1f}%  ->  {out}")
    print("Generando grafico de asado...")
    print("  ", grafico_asado(df))
    print("Generando tabla resumen...")
    tabla, out_csv, out_png = tabla_resumen(df)
    print(tabla.to_string(index=False))
    print("Listo. Salidas en:", OUT_DIR)


if __name__ == "__main__":
    main()
