# Beta 0.3.0b1: allineamento integrazioni utenze

- Card uguale nelle quattro integrazioni utenze: titolo "Bollette · <fornitore>", date GG/MM/AAAA, numero fattura visibile, pulsante "Archivia PDF mancanti", "1 fattura" al singolare, card presente in "Aggiungi card". La versione della card si aggiorna da sola.
- Azione `download_invoices` uniforme: account e numero fattura facoltativi; la risposta indica PDF salvati, già presenti e non scaricati.
- README: sezione "Ambito e manutenzione".
- Date della card nel formato GG/MM/AAAA. Il vecchio campo `invoice_id` dell'azione funziona ancora.
- Opzione di notifica per la sessione scaduta segnata "in dismissione"; avviso in Riparazioni solo per chi l'ha impostata, con l'alternativa (automazione sull'evento `contarina_session_expired`).

Da provare su HA TEST. Rollback: reinstallare l'ultima stabile da HACS e riavviare.
