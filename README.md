# Poder adquisitivo de los billetes argentinos

Análisis de la **pérdida de poder de compra** de los billetes de \$1.000, \$2.000, \$10.000 y \$20.000 desde que cada uno entró en circulación hasta **septiembre de 2026**, deflactando por el IPC (INDEC).

## ▶️ Ejecutar en Google Colab

Hacé click en el botón para abrir el notebook, ejecutar todo el código (`Entorno de ejecución → Ejecutar todo`) y obtener los gráficos y las tablas resumen. El notebook clona este repositorio automáticamente, así que trae los datos y las imágenes de los billetes sin configuración adicional.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/santiagoriverti/poder_adquisitivo_billetes/blob/main/notebooks/poder_adquisitivo_billetes.ipynb)

> También podés correrlo en local con: `python scripts/generar_graficos.py`

## ¿Qué genera?

1. **Un gráfico por billete** (\$1.000, \$2.000, \$10.000 y \$20.000): la **imagen del billete es el fondo del área por debajo de la curva** y se ve cada vez menos a medida que cae el poder de compra, desde su emisión hasta septiembre de 2026.
2. Un gráfico de **kilos de asado** que se pueden comprar por mes con un billete de \$2.000.
3. Una **tabla resumen** de la pérdida de poder de compra por billete y su denominación equivalente hoy.
4. Un **Excel** (`outputs/analisis_poder_compra.xlsx`) con todo el detalle para redactar el informe: hojas de notas/metodología, resumen de resultados, serie mensual completa y detalle del asado.

Cada salida se genera **dos veces**:

- **Versión normal** → `outputs/`
- **Versión con marca de agua** "Instituto de economía de UADE (INECO)" y fuentes (INDEC y BCRA para los billetes; BCRA e IPCV para el asado) → `outputs/con_marca_agua/`

Todas las imágenes se exportan a **600 DPI**.

## Resumen (septiembre 2026)

| Billete | Emisión | Poder de compra sep-26 | Pérdida acumulada | Equivale hoy a |
|--------:|:-------:|:----------------------:|:-----------------:|:--------------:|
| \$1.000  | 12/2017 | 1,0 %  | **99,0 %** | \$10 |
| \$2.000  | 05/2023 | 12,9 % | **87,1 %** | \$258 |
| \$10.000 | 05/2024 | 48,6 % | **51,4 %** | \$4.857 |
| \$20.000 | 11/2024 | 59,9 % | **40,1 %** | \$11.982 |

## Gráficos

### Billete de \$1.000
![Billete 1000](outputs/billete_1000_poder_compra.png)

### Billete de \$2.000
![Billete 2000](outputs/billete_2000_poder_compra.png)

### Billete de \$10.000
![Billete 10000](outputs/billete_10000_poder_compra.png)

### Billete de \$20.000
![Billete 20000](outputs/billete_20000_poder_compra.png)

### Kilos de asado por un billete de \$2.000
![Asado 2000](outputs/kg_asado_billete_2000.png)

### Tabla resumen
![Resumen](outputs/resumen_poder_compra.png)

## Estructura del repositorio

```
poder_adquisitivo_billetes/
├── README.md
├── docs/
│   ├── poder_adquisitivo_billetes.xlsx   # datos fuente (IPC, poder de compra, asado)
│   ├── MEMORIA.md                         # decisiones y estado del proyecto
│   ├── CONTEXTO.md                        # contexto y objetivo
│   └── DATOS_TECNICOS.md                  # metodología y detalles técnicos
├── images/                                # imágenes de los billetes (fondo de los gráficos)
├── notebooks/
│   └── poder_adquisitivo_billetes.ipynb   # notebook ejecutable en Colab
├── scripts/
│   └── generar_graficos.py                # lógica de graficado (fuente única)
└── outputs/                               # gráficos (600 DPI), CSV y Excel generados
    ├── analisis_poder_compra.xlsx          # Excel con todo el detalle para el informe
    └── con_marca_agua/                     # mismos gráficos con marca de agua INECO + fuentes
```

## Fuente

Elaboración propia en base al Índice de Precios al Consumidor (IPC) del INDEC y al precio del asado por kg.
