#####################################################
# S. Germani (stefano.germani@unipg.it)             #
#                                                   #
# Universià degli Studi di Perugia                  #
# Corso di Metodi Computazionali per la Fisica      #
#---------------------------------------------------#
#                                                   #
#    Esempio utilizzo modulo argparse               #
#                                                   #
#####################################################

import sys, os
import argparse  # Modulo standard per leggere argomenti e opzioni dalla riga di comando: 
                    # permette di configurare il comportamento del programma da terminale senza modificare il codice sorgente


def parse_arguments():
    # Crea il parser (l'oggetto che analizza i comandi scritti nel terminale)
    # description: testo mostrato nell'help generale
    # usage: esempio sintetico di come si lancia lo script
    parser = argparse.ArgumentParser(
        description='Esempio utilizzo argarse.',
        usage='python3 argparse_example.py  --opzione'
    )

    # Opzione booleana (flag): si può scrivere sia '-b' (forma breve) sia '--opzione1' (forma estesa).
    # action='store_true' significa che se l'opzione viene passata diventa True, altrimenti resta False.
    parser.add_argument(
        '-b', '--opzione1',
        action='store_true',
        help='Esempio di opzione booleana'
    )

    # Opzione con valore: accetta '-v' o '--opzione2' seguita da un valore.
    # Senza 'type', il valore viene salvato come stringa (str); se non viene passata, vale None.
    parser.add_argument(
        '-v', '--opzione2',
        action='store',
        help='Esempio di opzione con valore'
    )

    # Opzione con valore, tipo e default: accetta '-d' o '--opzione3' seguita da un numero.
    # type=int converte automaticamente il testo in intero (se passiamo qualcosa di non intero dà errore).
    # default=10 imposta il valore a 10 se l'utente non specifica l'opzione.
    parser.add_argument(
        '-d', '--opzione3',
        action='store',
        type=int,
        default=10,
        help='Esempio di opzione con valore tipo e default'
    )

    # Legge effettivamente gli argomenti passati da terminale e restituisce un oggetto con i valori
    return parser.parse_args()


def main():
    # Ottiene gli argomenti (es. args.opzione1, args.opzione2, args.opzione3)
    args = parse_arguments()

    # Utile per debug: mostra tutti i valori raccolti
    # print(args)

    # Controlla se l'utente ha attivato -b oppure --opzione1
    if args.opzione1 == True:
        print('---------------------------------------------')
        print('   Opzione 1 = True')
        print('---------------------------------------------')

    # Controlla se l'utente ha passato un valore per -v o --opzione2 (diverso da None)
    if args.opzione2 != None:
        print('---------------------------------------------')
        print('   Valore Opzione2:', args.opzione2)
        print('---------------------------------------------')

    # Controlla se il valore intero di -d / --opzione3 (default 10) supera 100
    if args.opzione3 > 100:
        print('---------------------------------------------')
        print('   Valore Opzione3 > 100:')
        print('---------------------------------------------')


# Esegue main() solo se il file viene lanciato direttamente come script
if __name__ == "__main__":
    main()