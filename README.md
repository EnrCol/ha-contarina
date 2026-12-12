# Contarina SOL per Home Assistant

![Icona di Contarina SOL](custom_components/contarina/brand/icon.png)

**Integrazione non ufficiale** per consultare in Home Assistant il calendario della raccolta differenziata, i contenitori, gli svuotamenti e le fatture dello [Sportello Online Contarina (SOL)](https://sol.servizicontarina.it/).

> **Versione stabile 0.2.9 · Home Assistant 2026.11 o successivo.** Progetto indipendente, non sviluppato, affiliato o approvato da Contarina S.p.A. Utilizza API SOL non pubbliche e soggette a modifica. Installa a tuo rischio; conserva i sistemi di raccolta già funzionanti fino al confronto dei dati.

[![Apri questo repository nel Marketplace di Home Assistant](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=EnrCol&repository=ha-contarina&category=integration)

## Funzionalità

- **Raccolta rifiuti:** calendario nativo, raccolte di oggi e domani, prossima raccolta.
- **Contenitori:** tipologia, capacità, svuotamenti dell'anno e data dell'ultimo svuotamento.
- **Secco:** stima del minimo annuo fatturato per una sola utenza domestica con un unico contenitore Secco attivo da 120 L: componenti SOL + 1. Gli svuotamenti **non sono gratuiti**; la composizione familiare della fattura può essere diversa da quella attuale.
- **Fatture:** ultima fattura, documenti da verificare, scadenze, storico e totale fatturato per anno. Dalla versione **0.2.7**, un sensore nativo `date` **Scadenza ultima fattura** per ciascuna utenza espone la data SOL della fattura più recente per emissione, con attributi `emissione`, `importo` (totale) e `stato`. Non equivale alla prossima scadenza insoluta. Gli importi fatturati **non sono necessariamente importi da pagare**.
- **PDF delle fatture (0.2.6):** card Lovelace inclusa (`custom:contarina-invoice-card`) con storico per anno e pulsanti **Apri PDF** (visualizzatore integrato, anche nell'app Companion) e **Scarica PDF**. I PDF vengono scaricati da SOL solo su richiesta e archiviati in `media/contarina/fatture/UTENZA/ANNO/AAAA-MM-GG-bolletta-rifiuti-contarina-NUMERO-ID.pdf`; il visualizzatore (pdf.js, Apache-2.0) è incluso nell'integrazione e funziona senza internet; l'azione `contarina.download_invoices` scarica tutte le fatture mancanti. Dalla 0.2.9 puoi usare un [archivio PDF su NAS](DASHBOARD_EXAMPLE.md#archivio-pdf-su-nas-facoltativo).
- **Primo accesso e riconnessione facilitati:** login al sito ufficiale SOL, poi preferito del browser per trasferire il JWT a Home Assistant senza copiarlo manualmente. È disponibile un codice di abbinamento per un altro browser o smartphone.
- **Sessione:** rinnovo automatico del JWT mentre Home Assistant e SOL restano raggiungibili; se scade, notifica persistente, Riparazioni ed eventuale notifica push configurata.

L'integrazione legge le API SOL con richieste GET: **non paga fatture, non cambia contratti e non comanda contenitori**. Non raccoglie né salva le credenziali username/password di SOL.

## Installazione rapida

**Requisito:** Home Assistant 2026.11.0 o successivo con accesso allo Sportello Online Contarina.

1. Usa il pulsante **Marketplace** qui sopra, oppure apri **Impostazioni → Marketplace → Aggiungi da link** e inserisci `https://github.com/EnrCol/ha-contarina`.
2. Aggiungi il repository come **integrazione**, installa la release stabile `v0.2.9` e riavvia Home Assistant se richiesto.
3. Apri **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Contarina SOL (unofficial)**.
4. Seleziona **Accedi a Contarina (consigliato)**. Nella pagina che si apre crea il preferito **Invia token a Home Assistant**, accedi a SOL e usa il preferito dalla pagina SOL autenticata.
5. Se il login avviene su un altro browser o dispositivo, inserisci il **codice di abbinamento** mostrato da Home Assistant (monouso, valido 10 minuti).
6. Se SOL restituisce una sola utenza attiva, Home Assistant la collega automaticamente. Negli altri casi seleziona le utenze da monitorare.

**Alternativa:** scegli **Avanzate: incolla il token manualmente**. Non incollare mai la password al posto del JWT.

Guide: [installazione e aggiornamenti](MARKETPLACE.md) · [primo login, smartphone e riconnessione](docs/LOGIN_ASSISTITO.md) · [FAQ](docs/FAQ.md).

## Card Lovelace di esempio

La card PDF è **inclusa** nell'integrazione e viene registrata automaticamente come risorsa al caricamento di Contarina (in modalità Lovelace storage). Dopo il collegamento a SOL, apri una dashboard privata → **Modifica → Aggiungi scheda → Manuale** e incolla:

```yaml
type: custom:contarina-invoice-card
title: Fatture Contarina
# entity: sensor.INSERISCI_ID_FATTURE_DISPONIBILI  # facoltativo, per una sola utenza
```

Dalla versione 0.2.11, **Scarica PDF** usa un URL HA firmato temporaneo; il metodo blob resta un fallback interno se la firma non è disponibile. Vedi [collaudo beta](docs/mobile-pdf-beta.md).

La card individua automaticamente le utenze configurate, mostra le fatture raggruppate per anno e offre **Apri PDF** / **Scarica PDF**. La proprietà `entity` è opzionale se desideri limitare la vista a un solo sensore *Fatture disponibili*: copia l'`entity_id` effettivo da **Strumenti per sviluppatori → Stati**; il prefisso dipende dal nome delle entità e non va indovinato.

Per una **dashboard completa a due viste**, con raccolta, svuotamenti, storico annuale e pulsante per archiviare i PDF, usa [DASHBOARD_EXAMPLE.md](DASHBOARD_EXAMPLE.md). La guida include **la card di collaudo con due tile** (scadenza e importo) e un riepilogo automatico delle **scadenze delle ultime fatture** per più utenze. Gli importi e gli identificativi di fattura sono dati personali: proteggi l'**intera istanza** e gli account HA; la sola restrizione di una dashboard non limita gli endpoint API.

### Esempio: scadenze di tutte le utenze (v0.2.7)

Aggiungi una normale card Markdown; non servono identificativi specifici delle utenze:

```yaml
type: markdown
title: Scadenze ultime fatture
content: |-
  {% set ns = namespace(count=0) %}
  {% for e in integration_entities('contarina') | sort %}
  {% if e.startswith('sensor.') and e.endswith('_scadenza_ultima_fattura') %}
  - **{{ state_attr(e, 'friendly_name') or e }}:**
    {{ states(e) if has_value(e) else 'Non disponibile' }}
    · {{ ('%.2f' | format(state_attr(e, 'importo') | float)) if is_number(state_attr(e, 'importo')) else '—' }} €
    · Stato SOL: {{ state_attr(e, 'stato') or 'Sconosciuto' }}
  {% set ns.count = ns.count + 1 %}
  {% endif %}
  {% endfor %}
  {% if ns.count == 0 %}Nessuna scadenza Contarina disponibile.{% endif %}
```

Il sensore indica la **scadenza della fattura più recente per emissione**, non la prossima fattura effettivamente insoluta. Per la versione a due tile analoga al TEST, consulta [la guida dashboard](DASHBOARD_EXAMPLE.md#6-scadenza-ultima-fattura).

## Stato del collaudo

**Verificato su Home Assistant 2026.11 reale, con una utenza domestica (beta 0.2.6b1, poi promossa a stabile senza modifiche alla logica):**

- Primo collegamento dal browser con SOL reale e completamento della scelta utenza.
- Rimozione e nuova configurazione: **23 entità ricreate con gli stessi `entity_id`**, e calendario/fatture/svuotamenti nuovamente disponibili.
- Storico di 11 fatture e riepiloghi annuali; sul TEST l'integrazione è caricata e la card PDF è stata confermata funzionante. Stima del minimo Secco verificata nel precedente collaudo.
- **v0.2.7b1 su Home Assistant TEST 2026.11.0:** nuovo sensore `device_class: date` caricato con scadenza, emissione, importo totale e stato SOL coerenti; aggiunta una sezione di collaudo nella vista *Fatture PDF* con tile scadenza/importo e dettaglio Markdown. Nessun identificativo reale incluso negli esempi pubblici.
- Confronto del calendario con la precedente fonte ICS per un intervallo campione: 25 date su 25 corrispondenti.

**v0.2.9b1 su Home Assistant TEST:** verificati il primo collegamento con una sola utenza attiva, le 23 entità, la coerenza tra sensori e calendario e i primi rinnovi automatici della sessione. L’archivio NAS è stato collaudato con PDF reali, rilettura e un secondo passaggio senza riscritture.

**Verificato nei test automatici / su istanza simulata:** abbinamento da altro browser, frontend Chrome, simulazione smartphone, gestione delle scadenze, controlli di origine, hassfest e HACS.

**Da verificare su più installazioni:** utenze non domestiche/condominiali, tutte le varianti di browser mobili, push Companion reale, rinnovi ininterrotti di lunga durata e comportamento su altri contratti. Il login facilitato **non sostituisce l'accesso a SOL e non aggira reCAPTCHA**.

## Limitazioni e sicurezza

- L'API SOL è privata e non documentata ufficialmente: modifiche lato Contarina possono interrompere l'integrazione.
- Il JWT è una **credenziale sensibile**, salvata nella configurazione Home Assistant e nei relativi backup. Non pubblicarla in issue, log, screenshot o chat.
- **Privacy fatture:** l'endpoint PDF accetta qualsiasi utente HA autenticato, non soltanto gli amministratori. La dashboard riservata agli amministratori **non costituisce un controllo di accesso ai PDF**. Anche Media, backup e permessi sul filesystem possono rendere i documenti accessibili. Leggi [privacy e sicurezza](docs/PRIVACY_SICUREZZA.md).
- Il rinnovo avviene normalmente ogni circa 10 minuti; un JWT scaduto non può essere rinnovato senza nuova autenticazione su SOL.
- La stima Secco è disponibile solo nei casi tariffari documentati e va confrontata con la fattura ufficiale.
- Le date dei sensori testuali precedenti sono mostrate in formato `GG-MM-AAAA`; per confronti e automazioni usa l'attributo `data_iso` quando presente. **Scadenza ultima fattura** è invece un sensore nativo `date`, con stato ISO `AAAA-MM-GG`.
- Le dashboard non sono installate automaticamente; gli aggiornamenti dell'integrazione possono richiedere un riavvio.
- Le immagini brand locali sono comprese nel pacchetto, ma la loro visualizzazione nel Marketplace dipende anche dal catalogo/cache Home Assistant. Consulta la [diagnostica del branding](docs/FAQ.md#licona-non-compare-nel-marketplace-o-nelle-integrazioni).

Approfondimenti: [privacy e sicurezza](docs/PRIVACY_SICUREZZA.md) · [specifica tecnica](SPEC_0_2.md) · [piano di test](TEST_PLAN.md).

## Versioni, supporto e contributi

- [Release](https://github.com/EnrCol/ha-contarina/releases) · [Changelog](CHANGELOG.md) · [Segnala un problema](https://github.com/EnrCol/ha-contarina/issues/new).
- Prima di aprire una issue leggi [FAQ](docs/FAQ.md) e [guida al contributo](docs/CONTRIBUTING.md); **non allegare JWT, dati di fatturazione o numeri di contratto reali**.
- Codice sorgente e test aperti; licenza [MIT](LICENSE).

**Contarina S.p.A. non fornisce assistenza per questa integrazione non ufficiale.**

## Ambito e manutenzione

Questa integrazione è considerata **completa**. Gli interventi futuri riguardano solo:

- bug e regressioni;
- modifiche del portale del fornitore;
- compatibilità con le nuove versioni di Home Assistant;
- funzionalità realmente utili a un numero significativo di utenti.

Non vengono accettate personalizzazioni per singoli casi o nuove opzioni di configurazione
che aumentano la complessità senza un beneficio generale. L'obiettivo è un'integrazione
affidabile e semplice da mantenere.
