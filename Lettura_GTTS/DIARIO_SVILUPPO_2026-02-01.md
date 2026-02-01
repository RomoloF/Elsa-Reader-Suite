# 📅 Diario di Sviluppo - Elsa Reader (01 Febbraio 2026)

Oggi abbiamo trasformato **Elsa Reader** in un sistema di sintesi vocale professionale, passando da una semplice estensione gTTS a una suite completa con supporto offline neurale, gestione documenti e interfaccia Side Panel.

---

## 🛠️ Attività Svolte (Sessione Pomeridiana/Serale)

### 1. Stabilizzazione Connessione e Architettura
- **Porta 5005**: Migrazione definitiva sulla porta 5005 per evitare conflitti con processi Python preesistenti sulla porta 5000.
- **Background Bridge**: Spostata la logica di comunicazione nel `background.js` (Service Worker) per aggirare le restrizioni di sicurezza di Chrome (CORS e Mixed Content) che bloccavano le richieste dal popup su siti HTTPS.
- **Persistenza**: Implementato `chrome.storage.local` per memorizzare Modalità (Online/Offline) e Velocità di lettura.

### 2. Creazione "Elsa Side Panel" (Nuova Estensione)
- Sviluppata una versione parallela dell'estensione che si apre nel **Pannello Laterale** di Chrome.
- **Vantaggi**: Il pannello non si chiude durante la navigazione o la selezione di file, permettendo un controllo costante dell'audio.

### 3. Supporto Multi-Formato (Documenti Locali)
- **PDF**: Integrazione libreria `PyMuPDF` (fitz) per estrazione testo ad alta velocità.
- **Word (DOCX)**: Integrazione libreria `python-docx`.
- **TXT, MB, MD**: Supporto nativo per file di testo semplice, estensioni personalizzate (.mb) e Markdown (.md).
- **Polling Intelligente**: Implementata rotta `/status` sul server per permettere all'estensione di sapere esattamente quando la generazione audio (anche di file lunghi) è terminata.

### 4. Feedback Visivo Avanzato (UI/UX)
- **Clessidra Animata**: Aggiunta un'animazione CSS sincronizzata con il server. La clessidra ruota finché Piper/Google non finiscono di generare l'audio.
- **Indicatori di Dimensione**: Il pannello ora mostra la grandezza del file MP3 generato (es. "0.68 MB") come conferma del lavoro svolto.
- **Stato Colorato**: Messaggi di stato in verde (successo) o rosso (errore) con font grandi e box evidenziati per la massima leggibilità.

### 5. Controllo Velocità
- Implementata la regolazione della velocità per la voce **Offline (Paola)** da 0.5x a 2.0x tramite il parametro `--length-scale` di Piper.

---

## 📂 Struttura File Aggiornata

| Cartella/File | Descrizione |
| :--- | :--- |
| `elsa_side_panel/` | **[NEW]** Nuova estensione Side Panel (Panel.html, Panel.js). |
| `elsa_extension/` | Versione classica a Popup (aggiornata con le nuove logiche). |
| `server_elsa_pro.py` | Server unificato (Porta 5005) con supporto PDF, DOCX, TXT e Polling. |
| `start_elsa_pro.sh` | Script di avvio automatico aggiornato alla porta 5005. |
| `elsa-reader.desktop`| Configurazione per l'avvio al boot di Linux. |
| `elsa_server.log` | Log unificato delle operazioni del server. |

---

## ✅ Risultati Finali
Il sistema è ora estremamente stabile. L'utente può navigare, selezionare testi o caricare interi libri in PDF/Word e ascoltarli con Paola (Offline) o Google (Online), regolando la velocità e vedendo in tempo reale lo stato dell'elaborazione tramite la clessidra e le info sulla dimensione del file.

---

## 🚀 Note Tecniche per il Futuro
- **Polling**: L'intervallo di polling è impostato a 800ms per un feedback reattivo senza sovraccaricare il server.
- **Buffer mpg123**: Risolto il blocco delle letture lunghe reindirizzando l'output del player su `DEVNULL`.
- **Integrità file**: I file temporanei usano prefissi `elsa_online_` e `elsa_offline_` per evitare sovrascritture accidentali.