
"""
Esercizio 3 - Applicazione di integrazione e derivazione numerica alla simulazione PET

Contesto:
In una simulazione PET, zone ad alta attività metabolica possono corrispondere sia a
tessuti fisiologicamente molto attivi sia a possibili regioni focali/lesioni con
maggiore densità di decadimenti rispetto a un fondo circostante. Non esiste una
soglia universale valida in assoluto, ma è possibile quantificare il segnale in
una finestra/regione di interesse tramite integrazione numerica e analizzare la
forma delle distribuzioni ricostruite tramite derivazione numerica, confrontando
diverse configurazioni strumentali.

Richieste:
1. Simulare con metodo Monte Carlo una sorgente composta da una regione ad alta
   attività (es. una zona centrale/focale con maggiore densità di decadimenti)
   immersa in un fondo a minore attività, calcolando le stime Time-of-Flight (ToF)
   per diverse configurazioni PET (variando risoluzione temporale, raggio o numero
   di pixel).
2. Integrare numericamente il profilo di eventi/densità in una finestra spaziale o 
    temporale scelta (regione di interesse vs.fondo o frazione cumulativa di eventi 
    entro una certa tolleranza) per valutare come l'incertezza temporale/geometrica 
    "spalma" il segnale.
3. Derivare numericamente tramite differenza centrale (per più valori del passo n)
   il profilo/istogramma ricostruito per osservare l'andamento dei fronti e
   l'effetto del rumore statistico al variare di n e della risoluzione temporale.
4. Confrontare i risultati tra configurazioni differenti e produrre grafici
   riassuntivi (es. distribuzioni, integrali/frazioni in finestra e derivate).
"""