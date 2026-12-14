# Programación no lineal: mezcla de mínimo costo para un fertilizante

Trabajo desarrollado en el curso **Investigación de Operaciones II** de la carrera de Ingeniería Civil Industrial (Universidad Central de Chile, 2026). Formula y resuelve un modelo de programación no lineal para decidir la receta de un fertilizante líquido que cumple una exigencia de calidad al menor costo, y analiza cómo cambia la decisión ante dos escenarios.

![Costo mínimo según la exigencia de calidad](img/sensibilidad_umbral.png)

## El problema

La empresa agroindustrial **BioFert** (caso académico) produce un fertilizante mezclando tres insumos. Por las interacciones químicas entre componentes, el rendimiento del producto no crece en proporción a cada insumo, sino con rendimientos decrecientes.

| Insumo | Costo ($/L) | Condición técnica |
|---|---|---|
| A | 10 | Al menos 40 % de la mezcla |
| B | 6 | Como máximo 50 % de la mezcla |
| C | 4 | Sin límite propio |

La mezcla debe sumar un litro y alcanzar un rendimiento mínimo de 1,2.

## Modelo

Variables: $x_A, x_B, x_C$, proporción de cada insumo en un litro de fertilizante.

$$\min Z = 10x_A + 6x_B + 4x_C$$

sujeto a

$$x_A \ge 0{,}40 \qquad x_B \le 0{,}50 \qquad x_A + x_B + x_C = 1$$

$$R(x) = 0{,}7\,x_A^{0{,}5} + 0{,}6\,x_B^{0{,}8} + 0{,}8\,x_C^{0{,}2} \ge 1{,}2 \qquad x_i \ge 0$$

La función objetivo es lineal, pero la restricción de rendimiento tiene exponentes fraccionarios: es una curva, no un plano. Eso descarta el método simplex y obliga a usar programación no lineal.

### Por qué el óptimo es confiable

Cada término de $R(x)$ es cóncavo (exponentes entre 0 y 1), así que el conjunto $R(x) \ge 1{,}2$ es convexo. Con objetivo lineal y región factible convexa, todo óptimo local es global. Por eso la solución que entrega el método GRG No Lineal de Excel Solver es la mejor posible, y así lo confirma resolver desde distintos puntos de partida.

## Resultados

| Escenario | Costo A | Umbral R | x_A | x_B | x_C | Costo ($/L) |
|---|---|---|---|---|---|---|
| **Base** | 10 | 1,2 | 0,4000 | 0,0388 | 0,5612 | **6,4775** |
| A sube 20 % | 12 | 1,2 | 0,4000 | 0,0388 | 0,5612 | 7,2775 |
| Umbral rebajado | 10 | 1,0 | 0,4000 | 0,0000 | 0,6000 | 6,4000 |

**Condiciones KKT en el óptimo base.** Las restricciones activas son el mínimo de A y el rendimiento.

| Multiplicador | Valor | Lectura |
|---|---|---|
| λ (rendimiento ≥ 1,2) | 3,00 | Cada 0,01 de calidad adicional cuesta cerca de $0,03 por litro |
| μ_A (x_A ≥ 0,40) | 5,10 | Bajar el mínimo de A en un punto ahorraría cerca de $0,05 por litro |

## Interpretación

- **El insumo A define el costo.** Ocupa el 40 % del volumen pero aporta el 62 % del costo ($4,00 de $6,48). Como ya está en su mínimo técnico, un alza de 20 % en su precio no cambia la receta y se traspasa completa al costo (+$0,80 por litro).
- **La calidad la aporta C, el insumo más barato.** B entra solo como ajuste fino, con 3,9 %, para cubrir la diferencia entre 1,165 (lo que rinde 40 % A y 60 % C) y la exigencia de 1,2.
- **Bajo 1,165 la restricción de calidad deja de estar activa** y el costo queda fijo en $6,40. Sobre ese valor, cada aumento de exigencia cuesta cada vez más, como muestra el gráfico.

### Recomendaciones a la gerencia

1. Asegurar el precio de A con contratos de mediano plazo y proveedores alternativos, porque es la variable con más efecto sobre el costo unitario.
2. Pedir al área técnica que evalúe si un mínimo de A menor al 40 % mantiene las propiedades del producto.
3. Operar con un margen de calidad (umbral entre 1,22 y 1,25, con costo de $6,54 a $6,67 por litro), ya que la mezcla óptima cumple la norma justo en el límite.

## Reproducir los cálculos

El modelo se resolvió en Excel Solver (GRG No Lineal) y se verificó en Python con `scipy.optimize.minimize` (método SLSQP).

```bash
pip install numpy scipy matplotlib
python biofert_pnl.py             # caso base, validación, KKT y escenarios
python biofert_pnl.py --grafico   # además genera img/sensibilidad_umbral.png
```

El notebook [`notebooks/BioFert_PNL_Python.ipynb`](notebooks/BioFert_PNL_Python.ipynb) desarrolla lo mismo paso a paso y se puede abrir en Google Colab.

## Contenido del repositorio

| Archivo | Descripción |
|---|---|
| `README.md` | Resumen del caso, el modelo y los resultados |
| `biofert_pnl.py` | Resolución del modelo, validación, multiplicadores KKT, escenarios y gráfico |
| `notebooks/BioFert_PNL_Python.ipynb` | Desarrollo paso a paso en Jupyter |
| `docs/Informe_PNL_BioFert.pdf` | Informe completo entregado en el curso (resolución con Excel Solver) |
| `img/sensibilidad_umbral.png` | Costo mínimo según el rendimiento exigido |

## Herramientas

- Programación no lineal, condiciones de Karush-Kuhn-Tucker y convexidad
- Excel Solver con el método GRG No Lineal
- Python 3 con NumPy, SciPy y matplotlib

## Lo que aprendí

- A reconocer cuándo un problema deja de ser lineal y por qué eso cambia el método: en PNL el óptimo puede quedar en cualquier punto de una frontera curva, no solo en un vértice.
- A usar la convexidad para saber si puedo confiar en un óptimo local antes de presentarlo como solución.
- A leer los multiplicadores de Lagrange como precios: cuánto cuesta cada restricción y cuál conviene revisar primero.
- Que en Solver los detalles numéricos importan: tuve que proteger las potencias con `MAX(x;0)` para que GRG no evaluara raíces de números negativos durante las iteraciones.

## Referencias

- Hillier, F. S., y Lieberman, G. J. (2010). *Introducción a la investigación de operaciones* (9.ª ed.). McGraw-Hill.
- Taha, H. A. (2011). *Investigación de operaciones* (9.ª ed.). Pearson Educación.
- Winston, W. L. (2005). *Investigación de operaciones: aplicaciones y algoritmos* (4.ª ed.). Thomson Learning.

---

**Walter Lobos Cárdenas** · Estudiante de Ingeniería Civil Industrial, Universidad Central de Chile
