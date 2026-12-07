# Esercizio 2: Derivate Segnale Oscilloscopio

import argparse
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

url = "https://raw.githubusercontent.com/s-germani/metodi-computazionali-fisica-2026/refs/heads/main/dati/integrazione_derivazione/oscilloscope.csv"

def carica_dati_oscilloscopio(url):
  """
    Legge il file CSV e restituisce tempo e i due canali come array NumPy.
    """
  # Legge il file CSV in un DataFrame pandas usando la virgola come separatore
  dfsig = pd.read_csv(url, sep=",")

  # Stampa controlli preliminari per verificare dimensioni e nomi delle colonne
  print("Dimensioni dati:", dfsig.shape)
  print("Colonne Data Frame:", list(dfsig.columns))

  # Estrae le colonne ('time', 'signal1', 'signal2') e le converte in array NumPy per poter fare operazioni matematiche
  t = dfsig["time"].to_numpy(dtype=float)
  ch1 = dfsig["signal1"].to_numpy(dtype=float)
  ch2 = dfsig["signal2"].to_numpy(dtype=float)

  return t, ch1, ch2


def derivata_differenza_centrale(x, y, n=1):
  """
    Calcola la derivata numerica dy/dx tramite differenza centrale a distanza n:
        y'(x_i) ≈ (y_{i+n} - y_{i-n}) / (x_{i+n} - x_{i-n})

    Restituisce:
    - x_centrale: i punti x interni in cui è definita la derivata
    - dy_dx: i valori della derivata calcolati in modo vettorizzato
    """
  # Controlla che n sia almeno 1 (non ha senso una distanza nulla o negativa tra campioni)
  if n < 1:
    raise ValueError("Il parametro n deve essere un intero >= 1.")

  # Controlla che l'array abbia abbastanza punti per calcolare i+n e i-n
  if len(y) <= 2 * n:
    raise ValueError(
        f"Numero di punti ({len(y)}) insufficiente per calcolare la derivata"
        f" con n={n}."
    )

  # Slicing vettorizzato:
  # - per un indice centrale i in [n, N-n-1], il punto avanti è i+n -> y[2*n:]
  # - il punto indietro è i-n -> y[:-2*n]
  # - l'ascissa centrale corrispondente è x[n:-n]
  x_centrale = x[n:-n]
  dy_dx = (y[2 * n :] - y[: -2 * n]) / (x[2 * n :] - x[: -2 * n])

  return x_centrale, dy_dx


def plot_segnali(t, ch1, ch2, minimi_ch1=None, minimi_ch2=None):
  """
    Produce il grafico dei due canali dell'oscilloscopio in funzione del tempo t.
    Se forniti, evidenzia anche i minimi trovati sui due canali.
    """
  # Crea una figura con 2 pannelli verticali che condividono l'asse temporale (sharex=True)
  fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

  # Pannello superiore: Canale 1
  axes[0].plot(t, ch1, color="limegreen", label="Canale 1", linewidth=1.2)
  if minimi_ch1 is not None:
    # Disegna un pallino rosso sul minimo globale del Canale 1
    axes[0].scatter(
        minimi_ch1[0],
        minimi_ch1[1],
        color="crimson",
        zorder=5,
        label="Minimo Ch1",
    )
  axes[0].set_ylabel("V [mV]", fontsize=12)
  axes[0].legend(fontsize=11)
  axes[0].grid(True, alpha=0.3)

  # Pannello inferiore: Canale 2
  axes[1].plot(t, ch2, color="darkorange", label="Canale 2", linewidth=1.2)
  if minimi_ch2 is not None:
    # Disegna un pallino rosso sul minimo globale del Canale 2
    axes[1].scatter(
        minimi_ch2[0],
        minimi_ch2[1],
        color="crimson",
        zorder=5,
        label="Minimo Ch2",
    )
  axes[1].set_xlabel("t [ns]", fontsize=12)
  axes[1].set_ylabel("V [mV]", fontsize=12)
  axes[1].legend(fontsize=11)
  axes[1].grid(True, alpha=0.3)

  # Specifiche (titolo ...) del grafico
  axes[0].set_title(
      "Segnali Oscilloscopio", fontsize=16, color="slategray", pad=12
  )
  plt.tight_layout()
  plt.show()


def plot_derivate(t, ch1, ch2, valori_n):
  """
    Calcola e visualizza le derivate dei due canali rispetto al tempo per
    ciascun valore di n presente in 'valori_n'.
    """
  # Crea una figura con 2 pannelli (uno per la derivata del Canale 1, uno per il Canale 2)
  fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

  # Cicla sui diversi valori di n per confrontare l'effetto del rumore 
  for n in valori_n:
    t_d1, d_ch1 = derivata_differenza_centrale(t, ch1, n=n)
    t_d2, d_ch2 = derivata_differenza_centrale(t, ch2, n=n)

    # Traccia la derivata del Canale 1 e del Canale 2 per il valore corrente di n
    axes[0].plot(t_d1, d_ch1, label=f"n = {n}", linewidth=1.2, alpha=0.85)
    axes[1].plot(t_d2, d_ch2, label=f"n = {n}", linewidth=1.2, alpha=0.85)

  # Configura etichette, legende e griglia per entrambi i pannelli
  axes[0].set_ylabel("d(Ch1)/dt [mV/ns]", fontsize=12)
  axes[0].legend(fontsize=11)
  axes[0].grid(True, alpha=0.3)

  axes[1].set_xlabel("t [ns]", fontsize=12)
  axes[1].set_ylabel("d(Ch2)/dt [mV/ns]", fontsize=12)
  axes[1].legend(fontsize=11)
  axes[1].grid(True, alpha=0.3)

  axes[0].set_title(
      "Derivate tramite differenza centrale al variare di n",
      fontsize=15,
      color="slategray",
      pad=12,
  )
  plt.tight_layout()
  plt.show()


def analizza_minimi(t, ch1, ch2):
  """
    Trova posizione (tempo t) e valore del minimo globale per ciascun canale
    e li stampa a terminale.
    """
  # np.argmin restituisce l'indice del valore minimo nell'array
  idx1 = int(np.argmin(ch1))
  idx2 = int(np.argmin(ch2))

  min1 = (t[idx1], ch1[idx1])
  min2 = (t[idx2], ch2[idx2])

  print("\n=== MINIMI DEI SEGNALI ===")
  print(
      f"Canale 1 -> valore minimo = {min1[1]:.4f} mV a t = {min1[0]:.4f} ns"
      f" (indice {idx1})"
  )
  print(
      f"Canale 2 -> valore minimo = {min2[1]:.4f} mV a t = {min2[0]:.4f} ns"
      f" (indice {idx2})"
  )

  return min1, min2


def parse_arguments():
  """Configura e legge gli argomenti passati da riga di comando."""
  parser = argparse.ArgumentParser(
      description=(
          "Analisi segnali oscilloscopio e derivata per differenza centrale."
      )
  )

  # Opzione per specificare l'URL o il percorso locale del file CSV
  parser.add_argument(
      "-u",
      "--url",
      default="oscilloscope.csv",
      help=(
          "URL o percorso del file CSV dei segnali (default: oscilloscope.csv)."
      ),
  )

  # Opzione per passare uno o più valori interi di n (es. -n 1 5 10 20)
  parser.add_argument(
      "-n",
      "--valori-n",
      type=int,
      nargs="+",
      default=[1, 5, 10, 20],
      help=(
          "Valori di n per la differenza centrale (default: 1 5 10 20)."
      ),
  )

  # Flag booleana opzionale per calcolare e mostrare i minimi dei segnali
  parser.add_argument(
      "--minimi",
      action="store_true",
      help="Calcola e stampa posizione e valore dei minimi dei segnali.",
  )

  return parser.parse_args()


def main():
  """Coordina l'esecuzione dell'intero esercizio."""
  # 1. Recupera i parametri dalla riga di comando
  args = parse_arguments()

  # 2. Legge il file da 'args.url' ed estrae tempo e segnali
  t, ch1, ch2 = carica_dati_oscilloscopio(url=args.url)

  # 3. Se richiesto con --minimi, ricava posizione e valore dei minimi
  min1 = min2 = None
  if args.minimi:
    min1, min2 = analizza_minimi(t, ch1, ch2)

  # 4. Mostra il grafico dei segnali originali
  plot_segnali(t, ch1, ch2, minimi_ch1=min1, minimi_ch2=min2)

  # 5. Calcola e mostra il grafico delle derivate per i vari valori di n
  plot_derivate(t, ch1, ch2, args.valori_n)


# Avvia main() solo se il file viene eseguito direttamente come script
if __name__ == "__main__":
  main()