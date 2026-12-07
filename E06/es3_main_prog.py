import matplotlib.pyplot as plt
import numpy as np

# Importiamo la classe e la funzione principale dal nostro modulo
from es3_prog import (
    configurazione_strumento,
    simula_pet_monte_carlo,
    stampa_spiegazione,
)

# 1. Definiamo diverse configurazioni PET da confrontare
configurazioni = [
    configurazione_strumento(
        raggio=20.0, risoluzione_temporale=0.1, num_pixel=1024
    ),
    configurazione_strumento(
        raggio=20.0, risoluzione_temporale=0.5, num_pixel=512
    ),
    configurazione_strumento(
        raggio=20.0, risoluzione_temporale=1.0, num_pixel=256
    ),
]

# Ordiniamo le configurazioni per risoluzione temporale crescente (grazie a __lt__)
configurazioni_ordinate = np.sort(np.array(configurazioni))

# Parametri della sorgente e della simulazione
n_eventi = 10000
raggio_sorgente = 5.0  # cm
lunghezza_z = 10.0  # cm

stampa_spiegazione()

# 2. Lanciamo la simulazione per ogni configurazione e stampiamo un confronto
for conf in configurazioni_ordinate:
  risultati = simula_pet_monte_carlo(
      n_eventi=n_eventi,
      raggio_sorgente=raggio_sorgente,
      lunghezza_z=lunghezza_z,
      strumento=conf,
  )

  # Deviazione standard della stima ToF lungo l'asse tra i due rivelatori
  errore_std_cm = np.std(risultati["delta_s_stimato"])
  print(f"{conf} -> deviazione standard stima ToF: {errore_std_cm:.2f} cm")