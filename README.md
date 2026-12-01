# Lavanderia Tycoon

Gioco di lavanderia industriale per smartphone e computer. I furgoni ritirano la biancheria sporca da hotel e ristoranti. Tu la smisti per tipologia, la lavi, la asciughi, la stiri sulla linea giusta, la imbusti e la carichi sul furgone per incassare. Con i guadagni sblocchi macchinari, addetti automatici, nuovi clienti e sei sedi: Borgo Lavanda, Riviera Azzurra, Città d'Arte, Alpi Innevate, Metropoli e Isola Tropicale.

## Giocare e installare

- **Tutti i dispositivi:** https://marco-kear.github.io/lavanderia/
- **iPhone e iPad:** aprilo in Safari, tocca *Condividi* e poi *Aggiungi alla schermata Home*. Si apre a schermo intero e funziona anche offline.
- **Android:** aprilo in Chrome e scegli *Installa app* (o *Aggiungi a schermata Home*) dal menu.

Comandi: trascina il dito sullo schermo per muoverti (sul computer WASD o le frecce). Per sbloccare qualcosa ti fermi sulle piazzole tratteggiate. Il salvataggio resta nel browser del dispositivo.

## Struttura

| Percorso | Contenuto |
|---|---|
| `index.html` | il gioco: un unico file HTML con canvas e JavaScript |
| `pwa/` | crea la versione web installabile: caratteri in locale, icone, manifest e service worker |
| `docs/` | sito pubblicato da GitHub Pages |

## Aggiornare il sito

```bash
python3 pwa/make_pwa.py     # rigenera docs/ da index.html (richiede Pillow)
```

Il service worker cambia versione da solo quando cambiano i contenuti. Chi ha già installato il gioco riceve l'aggiornamento alla visita successiva.
