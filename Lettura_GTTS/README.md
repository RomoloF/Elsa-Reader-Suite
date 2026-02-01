# 🗣️ Elsa Reader (Lettura_GTTS)

**Elsa Reader** è un sistema di sintesi vocale locale avanzato per Linux. Permette di leggere testi da pagine web (tramite estensione Chrome/Brave) utilizzando un server Python locale che gestisce la riproduzione audio con controlli completi (play, pausa, stop, avanti/indietro, volume).

---

## 🚀 Funzionalità

*   **Sintesi Vocale:** Utilizza `gTTS` (Google Text-to-Speech) per voci naturali in italiano.
*   **Controlli Player:** Avanti/Indietro veloce, Pausa/Riprendi, Stop immediato, Controllo Volume.
*   **Architettura Reattiva:** Il server controlla direttamente il processo `mpg123` per una latenza minima.
*   **Integrazione Browser:** Estensione dedicata per leggere intere pagine o testi selezionati.

---

## 📋 Prerequisiti

Prima di iniziare, assicurati di avere installato i seguenti componenti sul tuo sistema Linux:

### 1. Pacchetti di Sistema
Il player audio `mpg123` è fondamentale per il funzionamento del backend.

```bash
sudo apt update
sudo apt install python3 python3-pip mpg123
```

### 2. Librerie Python
Installa le dipendenze necessarie per il server Flask:

```bash
pip3 install flask flask-cors gTTS
```

---

## ⚙️ Installazione

### 1. Configurazione Server
Non è necessaria una compilazione. Assicurati solo che i file siano nella cartella corretta (es. `/home/romolo/Scrivania/gemini-corrector/Lettura_GTTS/`).

Rendi eseguibile lo script di avvio:
```bash
chmod +x start_elsa.sh
```

### 2. Installazione Estensione Chrome/Brave
1.  Apri il tuo browser (Chrome, Brave, Edge).
2.  Vai su `chrome://extensions`.
3.  Attiva la **Modalità sviluppatore** (in alto a destra).
4.  Clicca su **Carica estensione non pacchettizzata** (Load unpacked).
5.  Seleziona la cartella `elsa_extension` che si trova dentro la directory del progetto.

---

## ▶️ Utilizzo

### Avvio del Server
Puoi avviare il server in due modi:

**Manuale (da terminale):**
```bash
./start_elsa.sh
```

**Automatico (all'avvio):**
Puoi aggiungere `start_elsa.sh` alle "Applicazioni d'avvio" del tuo sistema desktop o creare un servizio systemd. Il file `elsa-reader.desktop` è già predisposto per l'integrazione desktop.

### Usare l'Estensione
1.  Apri una pagina web che vuoi ascoltare.
2.  Clicca sull'icona di **Elsa Reader** nella barra delle estensioni.
3.  Usa i pulsanti del popup per controllare la lettura:
    *   ▶️ **Leggi:** Inizia a leggere il testo principale della pagina.
    *   ⏸️ **Pausa:** Mette in pausa l'audio.
    *   ⏹️ **Stop:** Ferma la riproduzione.
    *   ⏩/⏪ **Seek:** Salta avanti o indietro nel testo.

---

## 🛠️ API Reference (Locale)

Il server risponde su `http://localhost:5000`.

| Endpoint | Metodo | Payload JSON | Descrizione |
| :--- | :--- | :--- | :--- |
| `/speak` | POST | `{"text": "..."}` | Genera e riproduce l'audio. |
| `/stop` | POST | `{}` | Ferma la riproduzione. |
| `/pause` | POST | `{}` | Mette in pausa/riprende. |
| `/volume` | POST | `{"volume": 50}` | Imposta il volume (0-100). |
| `/seek` | POST | `{"seconds": 10}` | Salta +/- N secondi (es. 10 o -10). |

---

## 📝 Troubleshooting

*   **L'audio non parte:** Verifica che `mpg123` sia installato (`mpg123 --version`).
*   **Il server non risponde:** Controlla il log `elsa_server.log` nella cartella del progetto per eventuali errori Python.
*   **Porta occupata:** Lo script `start_elsa.sh` cerca di uccidere automaticamente i processi sulla porta 5000. Se hai problemi, esegui `fuser -k 5000/tcp` manualmente.
