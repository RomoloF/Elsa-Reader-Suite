# Elsa Reader Suite 🎙️📖

Una suite completa di sintesi vocale per Linux, con supporto online (Google) e offline (Piper/Paola), integrazione con Chrome e il file manager Nemo.

## 🚀 Caratteristiche
- **Modalità Online**: Voce naturale tramite Google gTTS.
- **Modalità Offline**: Privacy e velocità con Piper (Voce Paola).
- **Supporto File**: PDF, Word (DOCX), TXT, MB, MD.
- **Interfaccia Chrome**: Estensione classica e Side Panel.
- **Integrazione Nemo**: Menu tasto destro con GUI professionale.
- **Controllo Audio**: Regolazione velocità e salvataggio MP3.

## 🛠️ Installazione

### 1. Clona il repository
```bash
git clone https://github.com/RomoloF/Elsa-Reader-Suite.git
cd Elsa-Reader-Suite/Lettura_GTTS
```

### 2. Installa le dipendenze
Esegui lo script di installazione automatica:
```bash
chmod +x install_dependencies.sh
./install_dependencies.sh
```

### 3. Avvio del Server
Il server deve essere attivo per far funzionare le estensioni:
```bash
chmod +x start_elsa_pro.sh
./start_elsa_pro.sh
```

## 🧩 Estensioni

### Chrome / Brave / Edge
1. Vai su `chrome://extensions/`.
2. Attiva la **Modalità sviluppatore**.
3. Clicca su **Carica estensione non impacchettata**.
4. Seleziona la cartella `elsa_side_panel` (consigliata) o `elsa_extension`.

### Nemo (File Manager)
Le azioni sono già incluse nella cartella `Estensione_Nemo`. Per installarle:
```bash
cp Estensione_Nemo/*.nemo_action ~/.local/share/nemo/actions/
```

## ⚙️ Configurazione Porta
Il sistema è configurato per utilizzare la porta **5006** per evitare conflitti di sistema.