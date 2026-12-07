# Esercizio 1: Oscillatore armonico 

import argparse
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import simpson


# --- Definizioni dei potenziali simmetrici rispetto all'origine ---

def potenziale_x6(x, k):
    """V(x) = k * x^6 (oscillatore anarmonico)."""
    return k * (x ** 6)


def potenziale_x2(x, k):
    """V_a(x) = k * x^2 (oscillatore armonico)."""
    return k * (x ** 2)


def potenziale_x4(x, k):
    """V(x) = k * x^4 (potenziale quartico simmetrico)."""
    return k * (x ** 4)


def potenziale_abs_3_2(x, k):
    """V(x) = k * |x|^(3/2) (potenziale simmetrico con esponente 3/2)."""
    return k * (np.abs(x) ** 1.5)


POTENZIALI = {
    "x6": ("V(x) = k x^6", potenziale_x6),
    "x2": ("V(x) = k x^2", potenziale_x2),
    "x4": ("V(x) = k x^4", potenziale_x4),
    "abs32": ("V(x) = k |x|^{3/2}", potenziale_abs_3_2),
}


# --- Calcolo numerico del periodo ---

def calcola_periodo_singolo(x0, potenziale_fn, k, m=1.0, n_punti=2000, eps=1e-6):
    """
    Calcola T(x0) = sqrt(8m) * int_0^{x0} dx / sqrt(V(x0) - V(x))
    fermandosi leggermente prima di x0 (a (1 - eps)*x0) per evitare la divergenza
    """
    x_max = x0 * (1.0 - eps)
    x = np.linspace(0.0, x_max, n_punti)

    v_x0 = potenziale_fn(x0, k)
    v_x = potenziale_fn(x, k)

    differenza = np.maximum(v_x0 - v_x, 1e-15)
    integrando = 1.0 / np.sqrt(differenza)

    integrale = simpson(integrando, x=x)
    return np.sqrt(8.0 * m) * integrale


def calcola_curva_periodo(x0_array, potenziale_fn, k, m=1.0, n_punti=2000, eps=1e-6):
   
    """Calcola l'array dei periodi T(x0) per tutti i valori in x0_array."""
    periodi = np.array([
        calcola_periodo_singolo(x0, potenziale_fn, k, m=m, n_punti=n_punti, eps=eps)
        for x0 in x0_array
    ])
    return periodi


# --- Argparse ---

def parse_arguments():
    
    # NOTA: per usare argparse usare su terminale (ad esempio) python3 nome_script.py -p x6 x2 -k 0.25
    
    parser = argparse.ArgumentParser(
        description="Confronto del periodo T(x0) per oscillatori con potenziali simmetrici."
    )
    parser.add_argument(
        "-p", "--potenziali",
        nargs="+",
        choices=list(POTENZIALI.keys()),
        default=["x6", "x2", "x4", "abs32"],
        help="Potenziali da visualizzare (es. -p x6 x2 x4 abs32). Default: tutti."
    )
    parser.add_argument(
        "-k", "--costante",
        type=float,
        default=0.1,
        help="Costante k del potenziale (default: 0.1)."
    )
    parser.add_argument(
        "-m", "--massa",
        type=float,
        default=1.0,
        help="Massa m del corpo oscillante (default: 1.0)."
    )
    parser.add_argument(
        "--xmax",
        type=float,
        default=4.5,
        help="Valore massimo del punto di partenza x0 (default: 4.5)."
    )
    parser.add_argument(
        "--n-x0",
        type=int,
        default=80,
        help="Numero di punti x0 su cui valutare T(x0) (default: 80)."
    )
    return parser.parse_args()


def main():
    args = parse_arguments()

    # Evitiamo x0 = 0 esatto per non avere un intervallo [0, 0] degenere
    x0_valori = np.linspace(0.2, args.xmax, args.n_x0)

    plt.figure(figsize=(9, 5.5))

    for chiave in args.potenziali:
        etichetta, funzione_v = POTENZIALI[chiave]
        T_valori = calcola_curva_periodo(
            x0_valori,
            funzione_v,
            k=args.costante,
            m=args.massa,
        )
        plt.plot(x0_valori, T_valori, linewidth=2, label=etichetta)
        print(f"{etichetta:22s} | T(x0_min) = {T_valori[0]:.4f} | T(x0_max) = {T_valori[-1]:.4f}")

    plt.xlabel(r"$x_0$")
    plt.ylabel(r"$T(x_0)$")
    plt.title(f"Periodo di oscillazione in funzione di $x_0$ ($k={args.costante}$, $m={args.massa}$)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()