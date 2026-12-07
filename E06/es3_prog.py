"""
Modulo di Simulazione Monte Carlo per PET
-----------------------------------------------------------------------------
Uso il metodo di Monte Carlo per descrivere le seguenti fasi fisiche e geometriche del sistema:

1. Sorgente (Decadimento beta+): 
   Generazione casuale delle posizioni di emissione (x, y, z) all'interno 
   del volume del paziente tramite distribuzioni uniformi.
   
2. Emissione dei fotoni: 
   Generazione isotropa nello spazio 3D di due fotoni da 511 keV emessi 
   in direzioni diametralmente opposte.
   
3. Interazione geometrica: 
   Calcolo dell'intersezione delle linee di volo dei fotoni con la corona 
   circolare dei rivelatori (configurabile per raggio e numero di pixel).
   
4. Time-of-Flight (ToF) e Rivelazione: 
   Modellazione del tempo di volo e aggiunta di un rumore gaussiano 
   per simulare la risoluzione temporale (jitter) dei rivelatori.
"""

import numpy as np

# Velocità della luce in cm/ns (utile per lavorare con raggi in cm e tempi in ns)
C_CM_NS = 29.9792458


class configurazione_strumento:
   # il primo blocco è uguale a quanto già fatto nell'es. 2 del dell'esercitazione 5 (E05)
   
  def __init__(self, raggio, risoluzione_temporale, num_pixel): # inizializzo l'oggetto savando raggio, risoluzione temporale e numero di pixel
    self.raggio = raggio
    self.risoluzione_temporale = risoluzione_temporale
    self.num_pixel = num_pixel
    self.passo_angolare = (2.0 * np.pi) / num_pixel # divido l'intero giro ($2\pi$ radianti) per il numero di pixel, così da sapere quanto è ampia in angolo ciascun pixel dell'anello

  def __lt__(self, altro):
    return self.risoluzione_temporale < altro.risoluzione_temporale

  def __gt__(self, altro):
    return self.risoluzione_temporale > altro.risoluzione_temporale

  def __repr__(self):
    return (
        f"PET(raggio={self.raggio} cm, res={self.risoluzione_temporale} ns,"
        f" pixel={self.num_pixel})"
    )


def genera_sorgente_3d(n_eventi, raggio_sorgente, lunghezza_z): #simulo dove avvengono i decadimenti dentro una sorgente cilindrica centrata nell'origine
  """1. Genera posizioni (x0, y0, z0) uniformi in un cilindro di raggio raggio_sorgente e altezza lunghezza_z."""
  u = np.random.uniform(0.0, 1.0, size=n_eventi) 
  r = raggio_sorgente * np.sqrt(u) # al fine di avere una densità uniforme nell'area del cerchio (e non centrata al centro)
  alfa = np.random.uniform(0.0, 2.0 * np.pi, size=n_eventi) #estraggo l'angolo polare sul piano xy tra 0 e 2pi

  x0 = r * np.cos(alfa) #converto ora le coordinate polari (r, alfa) in cartesiane sia per x0 che per y0
  y0 = r * np.sin(alfa)
  z0 = np.random.uniform(-lunghezza_z / 2.0, lunghezza_z / 2.0, size=n_eventi) #estraggo la quota lungo z in modo uniforme 
  return x0, y0, z0


def genera_direzione_isotropa_3d(n_eventi):
  """2. Genera versori (ux, uy, uz) isotropi in 3D (fotone 1: +u, fotone 2: -u)."""
  # Per l'isotropia sulla sfera: cos(theta) è uniforme in [-1, 1], phi uniforme in [0, 2*pi]
  cos_theta = np.random.uniform(-1.0, 1.0, size=n_eventi)
  sin_theta = np.sqrt(np.maximum(0.0, 1.0 - cos_theta**2))
  phi = np.random.uniform(0.0, 2.0 * np.pi, size=n_eventi) #angolo azimutale

  ux = sin_theta * np.cos(phi) # sono le tre componenti del versore 
  uy = sin_theta * np.sin(phi)
  uz = cos_theta
  return ux, uy, uz


def intersezione_corona_e_pixel(x0, y0, z0, ux, uy, uz, strumento):
  """
    3. Calcola l'intersezione della retta P_0 + t*u con il cilindro/corona circolare
    di raggio R = strumento.raggio (nel piano xy) e assegna l'indice di pixel.
    """
   # trovo dove i due fotoni colpiscono l'anello cilindrico e a quale pixel corrispondono
   
  R = strumento.raggio

  # sostituisco la retta P_0 + t*u nell'eq. del ciclindro (x^2+y^2 = R^2)
  # (x0 + t*ux)^2 + (y0 + t*uy)^2 = R^2  -->  a*t^2 + b*t + c = 0
  a = ux**2 + uy**2
  b = 2.0 * (x0 * ux + y0 * uy)
  c = x0**2 + y0**2 - R**2


  # Evita divisioni per zero se un raggio fosse puramente parallelo all'asse z
  maschera_valida = a > 1e-12
  delta = np.zeros_like(a) # calcolo il determinante $\Delta = b^2 - 4ac$
  delta[maschera_valida] = np.maximum(
      0.0, b[maschera_valida] ** 2 - 4.0 * a[maschera_valida] * c[maschera_valida]
  )
  sqrt_delta = np.sqrt(delta)


   #ora trovo i due valori del parametro t corripondenti alle due intersezioni con l'anello (lungo i due versi opposti)
  t1 = np.zeros_like(a)
  t2 = np.zeros_like(a)
  t1[maschera_valida] = (
      -b[maschera_valida] - sqrt_delta[maschera_valida]
  ) / (2.0 * a[maschera_valida])
  t2[maschera_valida] = (
      -b[maschera_valida] + sqrt_delta[maschera_valida]
  ) / (2.0 * a[maschera_valida])

  # Punti d'impatto 3D: sostituisco $t_1$ e $t_2$ nell'equazione della retta per ottenere le coordinate 3D dei due punti d'impatto
  p1x, p1y, p1z = x0 + t1 * ux, y0 + t1 * uy, z0 + t1 * uz
  p2x, p2y, p2z = x0 + t2 * ux, y0 + t2 * uy, z0 + t2 * uz



  # Angolo polare nel piano xy in [0, 2*pi) -> indice di pixel discreto
  ang1 = np.mod(np.arctan2(p1y, p1x), 2.0 * np.pi)
  ang2 = np.mod(np.arctan2(p2y, p2x), 2.0 * np.pi)
  
  
  # np.arctan2(y, x) trova l'angolo del punto d'impatto sul piano $xy$; 
   # np.mod(..., 2 * np.pi) lo porta in $[0, 2\pi)$.
   # Dividendo per passo_angolare e prendendo la parte intera inferiore (np.floor), ottengo l'indice del pixel (il % strumento.num_pixel è una sicurezza per evitare che un valore rasente $2\pi$ dia num_pixel invece di 0)

  pixel1 = np.floor(ang1 / strumento.passo_angolare).astype(int) % strumento.num_pixel
  pixel2 = np.floor(ang2 / strumento.passo_angolare).astype(int) % strumento.num_pixel


  # Distanza 3D percorsa da ciascun fotone dal punto di decadimento all'impatto: restituisce le due tuple con coordinate, pixel e distanza
  d1 = np.sqrt((p1x - x0) ** 2 + (p1y - y0) ** 2 + (p1z - z0) ** 2)
  d2 = np.sqrt((p2x - x0) ** 2 + (p2y - y0) ** 2 + (p2z - z0) ** 2)

  return (p1x, p1y, p1z, pixel1, d1), (p2x, p2y, p2z, pixel2, d2)


def simula_tof(d1, d2, strumento):
  """
    4. Calcola i tempi di volo, la differenza temporale misurata con rumore gaussiano
    e la stima ToF della posizione lungo la linea tra i due punti d'impatto.
    """

   #il tempo impiegato da ciascun fotone per raggiungere il rispettivo rilevatore si calcola come:
  t_arrivo_1 = d1 / C_CM_NS
  t_arrivo_2 = d2 / C_CM_NS

  # Aggiunta del rumore gaussiano sulla misura temporale del singolo rivelatore
  sigma_t = strumento.risoluzione_temporale
  rumore_1 = np.random.normal(0.0, sigma_t, size=len(d1))
  rumore_2 = np.random.normal(0.0, sigma_t, size=len(d2))

  delta_t_misurato = (t_arrivo_1 + rumore_1) - (t_arrivo_2 + rumore_2)


  # Stima dello spostamento lungo l'asse tra i due rivelatori a partire da delta_t:
  # se il decadimento è spostato verso il rivelatore 1, d1 < d2 -> delta_t < 0
  # delta_s = c * delta_t / 2 (rispetto al punto medio tra i due rivelatori)
  delta_s_stimato = 0.5 * C_CM_NS * delta_t_misurato

  return delta_t_misurato, delta_s_stimato


def simula_pet_monte_carlo(
    n_eventi, raggio_sorgente, lunghezza_z, strumento
):
  """Eseguiamo la simulazione Monte Carlo per un dato numero di eventi e una configurazione."""
  x0, y0, z0 = genera_sorgente_3d(n_eventi, raggio_sorgente, lunghezza_z)
  ux, uy, uz = genera_direzione_isotropa_3d(n_eventi)
  hit1, hit2 = intersezione_corona_e_pixel(
      x0, y0, z0, ux, uy, uz, strumento
  )
  delta_t, delta_s_stimato = simula_tof(hit1[4], hit2[4], strumento)

  return {
      "posizione_vera": (x0, y0, z0),
      "direzione": (ux, uy, uz),
      "hit1": hit1,
      "hit2": hit2,
      "delta_t": delta_t,
      "delta_s_stimato": delta_s_stimato,
  }
  
  
def stampa_spiegazione():
    testo = """
=== COME VIENE USATO IL METODO MONTE CARLO E LETTURA DEI RISULTATI ===

1. Metodo Monte Carlo nella simulazione PET:
   - Generiamo casualmente le posizioni dei decadimenti beta+ dentro la
     sorgente e le direzioni isotrope di emissione delle coppie di fotoni
     da 511 keV in direzioni opposte.
   - Calcoliamo l'intersezione delle traiettorie con la corona circolare di
     pixel e ricaviamo i tempi di volo, aggiungendo un rumore gaussiano
     legato alla risoluzione temporale per simulare l'incertezza reale dei
     rivelatori.

2. Cosa rappresentano i risultati stampati:
   - Ogni riga mostra una configurazione strumentale (raggio, risoluzione
     temporale e numero di pixel) ordinata per risoluzione temporale.
   - La 'deviazione standard stima ToF' indica la dispersione (in cm) della
     posizione stimata tramite differenza dei tempi di arrivo lungo la linea
     tra i due rivelatori: valori più bassi significano una localizzazione
     temporale più precisa.
========================================================================
"""
    print(testo)