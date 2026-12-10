# Beta 0.2.11b2: download PDF da smartphone

- Apri PDF: visualizzatore interno PDF.js locale.
- Scarica PDF: URL firmato HA valido 120 secondi, stessa origine, risposta attachment e nome originale.
- Blob interno soltanto se la firma non è disponibile; eliminato il terzo pulsante dopo il collaudo Android.
- Nessun PDF pubblico; controlli backend invariati. Nessun download automatico durante il polling.
- Testare app Companion e browser via Wi-Fi e rete mobile, indicando metodo di accesso, OS/app, pulsante ed errore. Non condividere URL firmati o bollette.
- Rollback: reinstallare la release stabile in HACS, riavviare HA e ricaricare il frontend.
