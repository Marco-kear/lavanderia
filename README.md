# Lavanderia Tycoon

Gioco di lavanderia industriale per smartphone e computer. I furgoni ritirano la biancheria sporca da hotel e ristoranti. Tu la smisti per tipologia, la lavi, la asciughi, la stiri sulla linea giusta, la imbusti e la carichi sul furgone per incassare. Con i guadagni sblocchi macchinari, addetti automatici, nuovi clienti e sei sedi: Borgo Lavanda, Riviera Azzurra, Città d'Arte, Alpi Innevate, Metropoli e Isola Tropicale.

Cosa c'è nel gioco:

- sei sedi, ognuna con il suo aspetto, musica, pavimento ed esterni animati, e un ciclo giorno/notte
- addetti automatici, potenziamenti che cambiano anche l'aspetto dei macchinari, deposito per posare la roba
- missioni a catena, ordini urgenti e VIP, reputazione a stelle, moltiplicatore per i furgoni pieni
- imprevisti: guasti da riparare, ore di punta, matrimoni; il capo d'oro con il mini-gioco della piega perfetta
- quando il gioco è chiuso la lavanderia continua a lavorare (fino a 3 ore): al rientro vedi il lavoro fatto e l'incasso ti aspetta alla Cassa; le fasi senza addetto né automazione restano ferme
- linea automatica per ogni sede completata, molto costosa ma molto produttiva: smistatrice automatica, lavacontinua con pressa, sacchi aerei, navetta per gli essiccatoi, nastri verso le linee di stiro, le imbustatrici e la spedizione, grandi contratti
- personalizzazione valida in tutte le sedi: nome e simbolo del marchio, colori, pareti, pavimento, divise e copricapi, furgoni, decorazioni (piante, bandiere, insegna luminosa, angolo caffè, statua d'oro)
- negozio con pacchetti di soldi (50K, 200K, 500K) pagati con Stripe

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

Il service worker cambia versione da solo quando cambiano i contenuti. Chi ha già installato il gioco riceve l'aggiornamento alla visita successiva.

## Pacchetti di soldi (Stripe)

Il negozio apre i link di pagamento Stripe. Al termine Stripe rimanda al gioco con un indirizzo del tipo
`https://marco-kear.github.io/lavanderia/?pacchetto=50k&k=CHIAVE&session_id={CHECKOUT_SESSION_ID}`, da impostare in Stripe nel link di pagamento (*Dopo il pagamento → Reindirizza i clienti al tuo sito web*). Il gioco controlla la chiave (nel codice c'è solo la sua impronta SHA-256), accredita i soldi una volta sola per ogni `session_id` e pulisce l'indirizzo. Le chiavi non sono nel repository. Il controllo avviene solo nel browser: chi conosce un indirizzo di ritorno valido potrebbe riusarlo con un codice di sessione inventato; per un controllo vero servirebbe un server che verifichi il pagamento con Stripe.

Nell'app Android le pagine esterne si aprono dentro l'app: dopo il pagamento il sito riporta l'indirizzo nell'app (`appassets.balistica`), così i soldi arrivano nella partita dell'app.

## App Android

L'APK riusa il contenitore Android di Balistica 155 (`android/base/`: una WebView a schermo intero che carica il gioco dai file dell'app, sorgente in `MainActivity.java`). Rispetto a Balistica, `classes.dex` ha due piccole modifiche: le pagine esterne (il pagamento) si aprono dentro l'app e il tasto Indietro, fuori dal gioco, torna alla pagina precedente. `build_apk.py` cambia nome del pacchetto (`com.marcokear.lavanderia`), nome dell'app, versione e icone, inserisce il gioco con i caratteri, allinea il file e lo firma con lo schema APK v2 (Android 7 o successivo).

La chiave di firma non è nel repository (`make_key.py` l'ha creata una volta sola). Per pubblicare un aggiornamento installabile sopra la versione precedente serve **la stessa chiave** e un `versionCode` più alto: 2, 3 e così via.
