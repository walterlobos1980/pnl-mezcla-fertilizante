"""
Programación no lineal aplicada al caso BioFert (mezcla de fertilizante).

Minimiza el costo por litro de una mezcla de tres insumos (A, B y C) sujeta a
restricciones de composición y a un rendimiento mínimo no lineal. Reproduce
los resultados obtenidos con Excel Solver (GRG No Lineal) usando SciPy (SLSQP).

Uso:
    pip install numpy scipy matplotlib
    python biofert_pnl.py            # caso base, validación, KKT y escenarios
    python biofert_pnl.py --grafico  # además guarda img/sensibilidad_umbral.png
"""
import sys

import numpy as np
from scipy.optimize import minimize

COSTOS = np.array([10.0, 6.0, 4.0])   # $ por litro de A, B y C
COEF = np.array([0.7, 0.6, 0.8])      # coeficientes de R(x)
EXPO = np.array([0.5, 0.8, 0.2])      # exponentes de R(x)
MIN_A, MAX_B = 0.40, 0.50
UMBRAL = 1.2


def rendimiento(x):
    """R(x) = 0,7·xA^0,5 + 0,6·xB^0,8 + 0,8·xC^0,2"""
    x = np.maximum(x, 0)              # evita potencias de negativos al iterar
    return float(np.sum(COEF * x**EXPO))


def resolver(costos=COSTOS, umbral=UMBRAL, x0=(0.4, 0.4, 0.2)):
    restricciones = [
        {"type": "eq", "fun": lambda x: x.sum() - 1},                 # suma = 1 L
        {"type": "ineq", "fun": lambda x: rendimiento(x) - umbral},   # R(x) >= U
    ]
    cotas = [(MIN_A, 1), (0, MAX_B), (0, 1)]
    return minimize(lambda x: costos @ x, x0, method="SLSQP", bounds=cotas,
                    constraints=restricciones,
                    options={"ftol": 1e-12, "maxiter": 500})


def multiplicadores(x, costos=COSTOS):
    """Multiplicadores KKT a partir de los insumos que no están en su cota (B y C)."""
    grad = COEF * EXPO * np.maximum(x, 1e-12) ** (EXPO - 1)   # dR/dxi
    lam = (costos[1] - costos[2]) / (grad[1] - grad[2])       # precio sombra de R
    nu = costos[2] - lam * grad[2]                            # multiplicador de la suma
    mu_a = costos[0] - lam * grad[0] - nu                     # multiplicador de xA >= 0,40
    return lam, nu, mu_a


def main():
    base = resolver()
    x = np.clip(base.x, 0, None)
    print("Caso base (umbral R >= 1,2)")
    print(f"  xA = {x[0]:.4f}   xB = {x[1]:.4f}   xC = {x[2]:.4f}")
    print(f"  Costo mínimo = ${base.fun:.4f} por litro   R(x) = {rendimiento(x):.4f}")

    print("\nValidación de restricciones")
    for nombre, ok, valor in [
        ("xA >= 0,40", x[0] >= MIN_A - 1e-6, x[0]),
        ("xB <= 0,50", x[1] <= MAX_B + 1e-6, x[1]),
        ("xA+xB+xC = 1", abs(x.sum() - 1) < 1e-6, x.sum()),
        ("R(x) >= 1,2", rendimiento(x) >= UMBRAL - 1e-6, rendimiento(x)),
    ]:
        print(f"  {nombre:<14} {valor:8.4f}   {'cumple' if ok else 'NO cumple'}")

    lam, nu, mu_a = multiplicadores(x)
    print("\nCondiciones KKT")
    print(f"  λ  (precio sombra del rendimiento) = {lam:.3f} $ por unidad de R")
    print(f"  ν  (multiplicador de la suma)      = {nu:.3f}")
    print(f"  μA (multiplicador de xA >= 0,40)   = {mu_a:.3f}  (> 0: A queda en su mínimo)")

    print("\nEscenarios")
    print(f"  {'Escenario':<22}{'xA':>8}{'xB':>8}{'xC':>8}{'Costo':>10}{'R(x)':>8}")
    escenarios = {
        "Base": (COSTOS, 1.2),
        "A +20% ($12)": (COSTOS * [1.2, 1, 1], 1.2),
        "Umbral R = 1,0": (COSTOS, 1.0),
    }
    for nombre, (c, u) in escenarios.items():
        r = resolver(c, u)
        xr = np.clip(r.x, 0, None)
        print(f"  {nombre:<22}{xr[0]:8.4f}{xr[1]:8.4f}{xr[2]:8.4f}"
              f"{r.fun:10.4f}{rendimiento(xr):8.4f}")

    if "--grafico" in sys.argv:
        grafico()


def grafico():
    import matplotlib.pyplot as plt

    umbrales = np.round(np.arange(1.00, 1.301, 0.01), 2)
    costos = [resolver(umbral=u).fun for u in umbrales]
    fig, ax = plt.subplots(figsize=(7, 3.8), dpi=150)
    ax.plot(umbrales, costos, color="#2a7ab0", linewidth=2)
    ax.axvline(1.165, color="#999", linestyle=":", linewidth=1)
    ax.text(1.163, 6.86, "R = 1,165\n(40% A + 60% C)", ha="right", fontsize=8, color="#555")
    for u, txt, dx, ha in [(1.0, "Umbral 1,0: $6,40", 6, "left"),
                           (1.2, "Base 1,2: $6,48", -8, "right")]:
        y = resolver(umbral=u).fun
        ax.plot(u, y, "o", color="#2a7ab0", markersize=7,
                markeredgecolor="white", markeredgewidth=1.5)
        ax.annotate(txt, (u, y), textcoords="offset points", xytext=(dx, 8),
                    ha=ha, fontsize=8.5)
    ax.set_xlabel("Rendimiento mínimo exigido R(x)")
    ax.set_ylabel("Costo mínimo ($ por litro)")
    ax.set_title("BioFert: costo mínimo de la mezcla según la exigencia de calidad", fontsize=10)
    ax.set_ylim(6.3, 7.0)
    coma = plt.FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ","))
    ax.xaxis.set_major_formatter(coma)
    ax.yaxis.set_major_formatter(coma)
    ax.grid(alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("img/sensibilidad_umbral.png")
    print("\nGráfico guardado en img/sensibilidad_umbral.png")


if __name__ == "__main__":
    main()
