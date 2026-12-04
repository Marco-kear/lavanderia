# Lavanderia Tycoon

Gioco di lavanderia industriale per smartphone e computer. I furgoni ritirano la biancheria sporca da hotel, ristoranti, ospedali, terme, aziende e palestre. Tu la smisti per tipologia, la lavi, la asciughi, la stiri sulla linea giusta, la imbusti e la carichi sul furgone per incassare. Con i guadagni sblocchi macchinari, addetti automatici, nuovi clienti e dieci sedi: Borgo Lavanda, Riviera Azzurra, Città d'Arte, Alpi Innevate, Metropoli, Isola Tropicale, Porto di Mare, Oasi nel Deserto, Valle dei Vigneti e Capitale Reale.

Cosa c'è nel gioco:

- dieci sedi, ognuna con il suo aspetto, musica, pavimento ed esterni animati, e un ciclo giorno/notte; le ultime quattro sono più grandi, con più clienti e clienti grandi (grand hotel, ospedali, terme), capannone più largo, più linee e più ornamenti
- ogni cliente manda la biancheria che userebbe davvero: hotel lenzuola, federe e spugne; ristoranti tovaglie e tovaglioli; ospedali lenzuola, federe e camici; terme spugne e lenzuola; aziende le divise da lavoro; palestre gli asciugamani
- le divise (abiti da lavoro e camici) hanno un carrello tutto loro: lavate e asciugate, si piegano nella Piegaabiti; compaiono nelle sedi con aziende od ospedali (dalle Alpi in poi), dove i carrelli diventano sei e le linee quattro
- più clienti hai, più gente, turisti e traffico passano per strada; vicino alle aziende passano operai col caschetto, vicino alle palestre sportivi con la borsa
- uffici: Amministrazione (il suo livello decide fin dove si possono potenziare i macchinari), Officina (manutentori e ricambi), Risorse umane (addetti più veloci e capaci), Ufficio commerciale (incassa da solo, di più con gli arredi); si potenziano fino al livello 5 e si arredano
- guasti legati all'usura: a volte si ripara subito, a volte serve un ricambio che arriva dopo un po' (o subito pagando l'espresso); i manutentori riparano e fanno la manutenzione preventiva
- addetti automatici, potenziamenti che cambiano anche l'aspetto dei macchinari, deposito per posare la roba
- missioni a catena, ordini urgenti e VIP, reputazione a stelle, moltiplicatore per i furgoni pieni
- imprevisti: ore di punta, matrimoni; il capo d'oro con il mini-gioco della piega perfetta
- quando il gioco è chiuso la lavanderia continua a lavorare (fino a 3 ore): al rientro vedi il lavoro fatto e l'incasso ti aspetta alla Cassa; le fasi senza addetto né automazione restano ferme
- linea automatica per ogni sede completata, molto costosa ma molto produttiva: smistatrice automatica, lavacontinua con pressa, sacchi aerei, navetta per gli essiccatoi, nastri verso le linee di stiro, le imbustatrici e la spedizione, grandi contratti
- personalizzazione valida in tutte le sedi: nome e simbolo del marchio, colori, pareti, pavimento, divise e copricapi, furgoni, decorazioni (piante, bandiere, insegna luminosa, angolo caffè, statua d'oro), pavimenti e arredi degli uffici
- negozio con pacchetti da 2, 8, 24 e 40 ore di incasso pagati con Stripe

## Giocare e installare

- **Tutti i dispositivi:** https://marco-kear.github.io/lavanderia/
- **iPhone e iPad:** aprilo in Safari, tocca *Condividi* e poi *Aggiungi alla schermata Home*. Si apre a schermo intero e funziona anche offline.
- **Android:** https://marco-kear.github.io/lavanderia/android/ (download diretto dell'APK). In alternativa aprilo in Chrome e scegli *Installa app* dal menu.

Comandi: trascina il dito sullo schermo per muoverti (sul computer WASD o le frecce). Per sbloccare qualcosa ti fermi sulle piazzole tratteggiate. Il salvataggio resta nel browser del dispositivo.

## Struttura

| Percorso | Contenuto |
|---|---|
| `index.html` | il gioco: un unico file HTML con canvas e JavaScript |
| `pwa/` | crea la versione web installabile: caratteri in locale, icone, manifest e service worker |
| `android/` | crea l'APK firmato e la pagina di download, senza Android SDK |
| `docs/` | sito pubblicato da GitHub Pages |

## Aggiornare il sito

```bash
pip install pillow cryptography
python3 pwa/make_pwa.py                                              # sito in docs/
python3 android/build_apk.py <chiave.p12> <password> <versionCode> <versionName>   # docs/android/
```

Il service worker cambia versione da solo quando cambiano i contenuti. Per far comparire nel gioco la finestra **Aggiornamento disponibile**, a ogni uscita alza `GAME_VER` in `index.html` e scrivi le novità in `GAME_NEWS`: `make_pwa.py` le copia in `docs/version.json`, che il gioco legge (senza cache) all'apertura e quando torna in primo piano. *Aggiorna ora* salva, svuota la cache e ricarica la versione nuova; dopo l'aggiornamento compare la finestra con le novità.

## Economia e fine gioco (2.3)

- **Pacchetti**: valgono ore di incasso (2, 8, 24, 40) della catena in quel momento: sede attuale (media mobile delle consegne; per una sede appena aperta almeno il 15% del suo incasso di fine sede), ufficio commerciale e altre sedi. L'importo mostrato nel negozio viene salvato prima di aprire Stripe e accreditato al ritorno.
- **Cassiere**: con l'Amministrazione al livello 3 la cassa e l'ufficio commerciale si incassano da soli.
- **Sedi che producono**: le sedi lasciate rendono il 30% del loro incasso, +8,75% per ogni macchina della linea automatica (100% con tutta); l'incasso arriva alla Cassa anche a gioco chiuso.
- **Automazione** acquistabile da metà sede (dopo l'addetto stiro; la lavacontinua quando ci sono tutte le lavatrici).
- **Ufficio commerciale**: 2,5% dei guadagni per livello (più gli arredi). **Manutentori**: stipendio del 2,5% delle consegne ciascuno.
- **Sedi nuove** partono con carrelli federe e spugne, linee piccole, piegaspugne, Amministrazione e addetti smistamento e carico.
- **Regole delle sedi**: Isola umidità (essiccatoi −25%), Porto salsedine (usura +60%) e sacchi infetti dell'ospedale (zona Sacchi ospedale, dritti in lavatrice), Deserto acqua scarsa (lavatrici −30%, la lavacontinua no), Vigneti vendemmia, Capitale banchetti a corte.
- **Fine gioco**: Contratti nazionali (potenziamento senza limite, +25% ciascuno) e Franchising (riparti dalla prima sede; stelle = radice di guadagnato/10 miliardi, +10% di incassi ciascuna).

## Reparto, personalizzazioni e trofei (2.4)

- **Linee di stiro**: introduttore (pinze e operatori: uno con l'addetto stiro, due con la squadra extra), mangano con 1-3 cilindri secondo le stelle delle calandre, piegatrice e impilatore; piegaspugne e piegaabiti con alette e impilatore.
- **Reparto** (sede per sede, prezzo in ore di incasso della sede): zona ristoro (addetti +10% velocità), spogliatoio (+2 capi), luci LED (+5% incasso, notte più chiara), colonnine (furgoni +20%), recupero acqua e calore (lavaggi +15%, annulla l'acqua scarsa), fotovoltaico (+10%), resina per reparti e murale.
- **Personalizzazioni** nuove: colore dei macchinari, livree dei furgoni, gilet e cartellino, aiuole, parcheggio, logo in rilievo, sala riunioni. I prezzi crescono con la sede più avanzata (dalla Metropoli in poi).
- **Trofei**: 16 obiettivi, ognuno vale 5 minuti di incasso; si vedono nel menu Sedi e nella bacheca dell'arredo Trofei.

## Ogni giorno, qualità e lingue (2.5)

- Dalla seconda sede: premio del giorno con serie di 7 giorni e tre missioni del giorno (10 minuti di incasso ciascuna, 20 in più se le fai tutte).
- Eventi del periodo in base alla data: Natale (tovaglie +30%, albero, lucine e neve), influenza (ospedali), estate (spugne), Halloween.
- Macchie: alcuni capi arrivano macchiati; il lavaggio ne toglie una parte, il Banco smacchiatura del Reparto le tratta allo smistamento. Un capo macchiato consegnato non viene pagato e abbassa la reputazione.
- Detersivo: tanica su ogni lavatrice (circa 15 minuti di lavaggio continuo); finito, i lavaggi rallentano. Si riordina dal pulsante a destra; con l'Amministrazione al livello 2 si riordina da solo.
- Chip RFID per le divise (Reparto, solo nelle sedi con divise): divise +15%.
- Addetti con nome e livello: +2% di velocità a livello, fino al 10 (Statistiche → La squadra).
- Impostazioni (ingranaggio): audio, lingua, codice di salvataggio da copiare e incollare, statistiche con grafico degli incassi, privacy.
- Inglese: dizionario dentro il gioco che traduce finestre, testi e scritte disegnate; lingua scelta dal telefono o dalle Impostazioni.
- Grafica alla risoluzione piena dello schermo (fino a 3x); il pavimento è diviso in strisce per restare leggero sulla GPU.
- `pwa/privacy.html` (privacy e condizioni, italiano e inglese) e `store/scheda_play_store.md` (testi per Google Play).

## Pacchetti di soldi (Stripe)

Il negozio apre i link di pagamento Stripe. Al termine Stripe rimanda al gioco con un indirizzo del tipo
`https://marco-kear.github.io/lavanderia/?pacchetto=50k&k=CHIAVE&session_id={CHECKOUT_SESSION_ID}`, da impostare in Stripe nel link di pagamento (*Dopo il pagamento → Reindirizza i clienti al tuo sito web*). Il gioco controlla la chiave (nel codice c'è solo la sua impronta SHA-256), accredita i soldi una volta sola per ogni `session_id` e pulisce l'indirizzo. Le chiavi non sono nel repository. Il controllo avviene solo nel browser: chi conosce un indirizzo di ritorno valido potrebbe riusarlo con un codice di sessione inventato; per un controllo vero servirebbe un server che verifichi il pagamento con Stripe.

Nell'app Android le pagine esterne si aprono dentro l'app. Dalla 2.1 l'app gioca dal sito, quindi i soldi arrivano direttamente nella sua partita; per l'app 2.0 (che giocava dai file interni, `appassets.balistica`) il sito riporta ancora l'indirizzo di ritorno nell'app.

## App Android

L'APK riusa il contenitore Android di Balistica 155 (`android/base/`: una WebView a schermo intero che carica il gioco dai file dell'app, sorgente in `MainActivity.java`). Rispetto a Balistica, `classes.dex` ha due piccole modifiche: le pagine esterne (il pagamento) si aprono dentro l'app e il tasto Indietro, fuori dal gioco, torna alla pagina precedente. `build_apk.py` cambia nome del pacchetto (`com.marcokear.lavanderia`), nome dell'app, versione e icone, inserisce il gioco con i caratteri, allinea il file e lo firma con lo schema APK v2 (Android 7 o successivo).

Dalla versione 2.1 la pagina iniziale dell'app è `android/bootstrap.html`: apre il gioco dal sito con `?app=1`, così l'app riceve gli aggiornamenti come il sito (dopo la prima apertura il service worker lo rende giocabile anche offline). Alla prima apertura serve internet; la partita fatta con l'app 2.0 viene passata al sito nell'indirizzo (`#import=`) e il sito la adotta una volta sola, se è più avanti di quella che ha. Se alla prima apertura manca la rete si gioca la copia inclusa nell'app (`game.html`).

La chiave di firma non è nel repository (`make_key.py` l'ha creata una volta sola). Per pubblicare un aggiornamento installabile sopra la versione precedente serve **la stessa chiave** e un `versionCode` più alto: 2, 3 e così via.
