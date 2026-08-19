# Contexto del proyecto

## Objetivo

Medir y visualizar la **pérdida de poder de compra** de los billetes de mayor denominación de Argentina (\$1.000, \$2.000, \$10.000 y \$20.000) desde el mes en que cada uno entró en circulación hasta **septiembre de 2026**, usando la inflación (IPC del INDEC) como deflactor.

La idea central es comunicar visualmente cómo la inflación "achica" el valor real de cada billete: en los gráficos, la imagen del billete se reduce de tamaño a medida que cae su poder de compra.

## Preguntas que responde

1. ¿Cuánto poder de compra perdió cada billete desde que se emitió?
2. ¿A qué denominación (en pesos de su emisión) equivale hoy cada billete?
3. ¿Cuánto asado se puede comprar mes a mes con un billete de \$2.000?

## Alcance temporal

| Billete | Emisión | Fin del análisis |
|--------:|:-------:|:----------------:|
| \$1.000  | 12/2017 | 09/2026 |
| \$2.000  | 05/2023 | 09/2026 |
| \$10.000 | 05/2024 | 09/2026 |
| \$20.000 | 11/2024 | 09/2026 |

## Entregables

- 4 gráficos de poder de compra (uno por billete), con la imagen del billete de fondo y "achicándose", a 600 DPI.
- 1 gráfico de kilos de asado por billete de \$2.000.
- 1 tabla resumen (CSV + imagen).
- Notebook ejecutable en Google Colab, accesible desde el README.

## Público

Comunicación / difusión económica. Los gráficos están pensados para ser autoexplicativos y compartibles.
