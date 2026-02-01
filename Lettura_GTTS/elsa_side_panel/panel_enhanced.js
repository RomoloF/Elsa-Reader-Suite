const statusDiv = document.getElementById('status');
const pauseBtn = document.getElementById('pauseBtn');
const modeSelect = document.getElementById('modeSelect');
const speedSelect = document.getElementById('speedSelect');
const loader = document.getElementById('loader');
const volValue = document.getElementById('volValue');
const SERVER_URL = "http://127.0.0.1:5006";
let isPaused = false;
let statusInterval = null;

// ===== FUNZIONI UI MIGLIORATE =====
function showLoader(text = "Elaborazione...", subtitle = "Sto generando l'audio...") {
    loader.style.display = 'flex';
    document.querySelector('.loader-text').textContent = text;
    document.querySelector('.loader-subtitle').textContent = subtitle;
    
    // Aggiungi animazione entrance
    loader.classList.remove('animate-in');
    void loader.offsetWidth; // Force reflow
    loader.classList.add('animate-in');
}

function hideLoader() {
    loader.style.display = 'none';
}

function updateStatus(text, type = 'success') {
    const statusBox = document.getElementById('status');
    const statusText = statusBox.querySelector('.status-text');
    const statusIcon = statusBox.querySelector('.status-icon');
    
    // Rimuovi tutte le classi di stato
    statusBox.classList.remove('success', 'error', 'processing');
    
    // Aggiungi la classe appropriata
    statusBox.classList.add(type);
    statusBox.style.display = 'flex';
    
    // Aggiorna testo e icona
    statusText.textContent = text;
    
    switch(type) {
        case 'success':
            statusIcon.textContent = '✓';
            break;
        case 'error':
            statusIcon.textContent = '✕';
            break;
        case 'processing':
            statusIcon.textContent = '⏳';
            break;
    }
    
    // Animazione entrance
    statusBox.classList.remove('animate-in');
    void statusBox.offsetWidth;
    statusBox.classList.add('animate-in');
}

// ===== FUNZIONI CORE =====
async function askElsaToSpeak(text, mode, speed) {
    showLoader("Generazione audio...", "Sto convertendo il testo in voce...");
    updateStatus("Inizio elaborazione...", 'processing');
    
    try {
        const response = await fetch(`${SERVER_URL}/speak`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text, mode: mode, speed: parseFloat(speed) })
        });
        
        if (response.ok) {
            startStatusPolling();
        } else {
            updateStatus("Errore del server", 'error');
            hideLoader();
        }
    } catch (e) {
        updateStatus("Errore di connessione", 'error');
        hideLoader();
    }
}

function startStatusPolling() {
    if (statusInterval) clearInterval(statusInterval);
    
    let pollCount = 0;
    statusInterval = setInterval(async () => {
        pollCount++;
        try {
            const res = await fetch(`${SERVER_URL}/status`);
            const data = await res.json();
            
            if (!data.is_generating) {
                hideLoader();
                clearInterval(statusInterval);
                statusInterval = null;
                
                const sizeInfo = data.size_mb > 0 ? ` (${data.size_mb} MB)` : "";
                updateStatus(`Riproduzione avviata${sizeInfo}`, 'success');
            } else {
                // Aggiorna il loader durante il polling
                if (pollCount % 3 === 0) {
                    showLoader("Elaborazione in corso...", "Ancora pochi secondi...");
                }
            }
        } catch (e) {
            console.error("Polling error:", e);
            if (pollCount > 10) { // Timeout dopo 10 secondi
                updateStatus("Timeout del server", 'error');
                hideLoader();
                clearInterval(statusInterval);
                statusInterval = null;
            }
        }
    }, 800);
}

// ===== GESTIONE IMPOSTAZIONI =====
function loadSettings() {
    chrome.storage.local.get(['elsaMode', 'elsaSpeed'], (result) => {
        if (result.elsaMode) {
            modeSelect.value = result.elsaMode;
        }
        if (result.elsaSpeed) {
            speedSelect.value = result.elsaSpeed;
        }
    });
}

function saveSettings() {
    chrome.storage.local.set({ 
        elsaMode: modeSelect.value,
        elsaSpeed: speedSelect.value
    });
}

// ===== GESTIONE PULSANTI =====
function updatePauseBtnState(paused) {
    isPaused = paused;
    const btnText = pauseBtn.querySelector('span:nth-child(2)');
    const btnIcon = pauseBtn.querySelector('span:nth-child(1)');
    
    if (paused) {
        btnIcon.textContent = '▶️';
        btnText.textContent = 'Riprendi';
        pauseBtn.classList.remove('btn-primary');
        pauseBtn.classList.add('btn-success');
    } else {
        btnIcon.textContent = '⏸️';
        btnText.textContent = 'Pausa';
        pauseBtn.classList.remove('btn-success');
        pauseBtn.classList.add('btn-primary');
    }
}

// ===== EVENT LISTENERS =====
document.addEventListener('DOMContentLoaded', () => {
    loadSettings();
    
    // Animazione entrance per tutti gli elementi
    const elements = document.querySelectorAll('.animate-in');
    elements.forEach((el, index) => {
        setTimeout(() => {
            el.style.opacity = '0';
            el.style.transform = 'translateY(20px)';
            void el.offsetWidth;
            el.style.transition = 'all 0.5s ease-out';
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        }, index * 100);
    });
});

// Carica impostazioni
chrome.storage.local.get(['elsaMode', 'elsaSpeed'], (result) => {
    if (result.elsaMode) modeSelect.value = result.elsaMode;
    if (result.elsaSpeed) speedSelect.value = result.elsaSpeed;
});

modeSelect.addEventListener('change', () => {
    chrome.storage.local.set({ elsaMode: modeSelect.value });
    // Feedback visivo
    updateStatus(`Modalità cambiata: ${modeSelect.options[modeSelect.selectedIndex].text}`, 'success');
    setTimeout(() => updateStatus('Pronto', 'success'), 2000);
});

speedSelect.addEventListener('change', () => {
    chrome.storage.local.set({ elsaSpeed: speedSelect.value });
    // Feedback visivo
    updateStatus(`Velocità: ${speedSelect.options[speedSelect.selectedIndex].text}`, 'success');
    setTimeout(() => updateStatus('Pronto', 'success'), 2000);
});

// Bottone Leggi Pagina
document.getElementById('readBtn').addEventListener('click', async () => {
    const mode = modeSelect.value;
    const speed = speedSelect.value;
    
    updateStatus("Analisi pagina...", 'processing');
    
    try {
        let [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        
        chrome.scripting.executeScript({
            target: { tabId: tab.id },
            func: () => {
                const selection = window.getSelection().toString();
                return selection ? selection : document.body.innerText;
            }
        }, (results) => {
            if (results && results[0] && results[0].result) {
                const textLength = results[0].result.length;
                updateStatus(`Testo trovato: ${textLength} caratteri`, 'success');
                setTimeout(() => {
                    askElsaToSpeak(results[0].result, mode, speed);
                    updatePauseBtnState(false);
                }, 1000);
            } else {
                updateStatus("Nessun testo trovato sulla pagina", 'error');
            }
        });
    } catch (e) {
        updateStatus("Errore nell'analisi della pagina", 'error');
    }
});

// Gestione file
const pdfInput = document.getElementById('pdfInput');
document.getElementById('pdfBtn').addEventListener('click', () => {
    pdfInput.click();
});

pdfInput.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    const fileName = file.name;
    const fileSize = (file.size / 1024 / 1024).toFixed(2);
    
    updateStatus(`Caricamento: ${fileName} (${fileSize} MB)`, 'processing');
    showLoader("Conversione file...", "Sto elaborando il documento...");
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('mode', modeSelect.value);
    formData.append('speed', speedSelect.value);
    
    try {
        const response = await fetch(`${SERVER_URL}/read_pdf`, { 
            method: 'POST', 
            body: formData 
        });
        
        if (response.ok) {
            updateStatus(`File ${fileName} inviato con successo`, 'success');
            startStatusPolling();
        } else {
            updateStatus(`Errore nell'elaborazione di ${fileName}`, 'error');
            hideLoader();
        }
    } catch (err) {
        updateStatus("Errore di connessione al server", 'error');
        hideLoader();
    }
});

// Controlli riproduzione
document.getElementById('stopBtn').addEventListener('click', () => {
    fetch(`${SERVER_URL}/stop`, { method: 'POST' });
    updateStatus("Riproduzione fermata", 'success');
    if (statusInterval) clearInterval(statusInterval);
    hideLoader();
    updatePauseBtnState(false);
});

pauseBtn.addEventListener('click', () => {
    fetch(`${SERVER_URL}/pause`, { method: 'POST' });
    updatePauseBtnState(!isPaused);
    updateStatus(isPaused ? "Ripresa" : "Pausa", 'success');
});

document.getElementById('downloadBtn').addEventListener('click', () => {
    updateStatus("Download in corso...", 'processing');
    chrome.downloads.download({ 
        url: `${SERVER_URL}/download`, 
        filename: `elsa_lettura_${new Date().toISOString().slice(0,10)}.mp3` 
    });
    setTimeout(() => updateStatus("Download avviato", 'success'), 1000);
});

// Controlli seek
document.getElementById('backBtn').addEventListener('click', () => {
    fetch(`${SERVER_URL}/seek`, { 
        method: 'POST', 
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ seconds: -10 }) 
    });
    updateStatus("Indietro 10 secondi", 'success');
});

document.getElementById('fwdBtn').addEventListener('click', () => {
    fetch(`${SERVER_URL}/seek`, { 
        method: 'POST', 
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ seconds: 10 }) 
    });
    updateStatus("Avanti 10 secondi", 'success');
});

// Volume
document.getElementById('volSlider').addEventListener('input', (e) => {
    const value = e.target.value;
    volValue.textContent = `${value}%`;
    
    // Invia il comando al server
    fetch(`${SERVER_URL}/volume`, { 
        method: 'POST', 
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ volume: parseInt(value) }) 
    });
});

// Inizializza
updateStatus("Pronto all'uso", 'success');