const statusDiv = document.getElementById('status');
const pauseBtn = document.getElementById('pauseBtn');
const modeSelect = document.getElementById('modeSelect');
const speedSelect = document.getElementById('speedSelect');
const loader = document.getElementById('loader');
const volValue = document.getElementById('volValue');
let isPaused = false;

// ===== FUNZIONI UI MIGLIORATE =====
function showLoader(text = "Elaborazione...") {
    loader.style.display = 'flex';
    document.querySelector('.loader-text').textContent = text;
    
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
    // Animazione entrance per tutti gli elementi
    const elements = document.querySelectorAll('.animate-in');
    elements.forEach((el, index) => {
        setTimeout(() => {
            el.style.opacity = '0';
            el.style.transform = 'translateY(10px)';
            void el.offsetWidth;
            el.style.transition = 'all 0.3s ease-out';
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        }, index * 50);
    });
    
    // Inizializza stato
    updateStatus("Pronto all'uso", 'success');
});

// Carica le impostazioni salvate
chrome.storage.local.get(['elsaMode', 'elsaSpeed'], (result) => {
    if (result.elsaMode) modeSelect.value = result.elsaMode;
    if (result.elsaSpeed) speedSelect.value = result.elsaSpeed;
});

// Salva le impostazioni quando cambiano
modeSelect.addEventListener('change', () => {
    chrome.storage.local.set({ elsaMode: modeSelect.value });
    // Feedback visivo
    updateStatus(`Modalità: ${modeSelect.options[modeSelect.selectedIndex].text}`, 'success');
    setTimeout(() => updateStatus('Pronto', 'success'), 1500);
});

speedSelect.addEventListener('change', () => {
    chrome.storage.local.set({ elsaSpeed: speedSelect.value });
    // Feedback visivo
    updateStatus(`Velocità: ${speedSelect.options[speedSelect.selectedIndex].text}`, 'success');
    setTimeout(() => updateStatus('Pronto', 'success'), 1500);
});

// LEGGI
document.getElementById('readBtn').addEventListener('click', async () => {
    const mode = modeSelect.value;
    const speed = speedSelect.value;
    
    updateStatus("Analisi pagina...", 'processing');
    showLoader("Estrazione testo...");
    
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
                updateStatus(`Testo: ${textLength} caratteri`, 'success');
                hideLoader();
                
                setTimeout(() => {
                    chrome.runtime.sendMessage({
                        action: "speak",
                        text: results[0].result,
                        mode: mode,
                        speed: parseFloat(speed)
                    });
                    updateStatus(`Invio a ${mode}...`, 'processing');
                    updatePauseBtnState(false);
                }, 1000);
            } else {
                updateStatus("Nessun testo trovato", 'error');
                hideLoader();
            }
        });
    } catch (e) {
        updateStatus("Errore analisi pagina", 'error');
        hideLoader();
    }
});

// PAUSA
pauseBtn.addEventListener('click', () => {
    chrome.runtime.sendMessage({ action: "command", command: "pause" });
    updatePauseBtnState(!isPaused);
    updateStatus(isPaused ? "Ripresa" : "Pausa", 'success');
});

// STOP
document.getElementById('stopBtn').addEventListener('click', () => {
    chrome.runtime.sendMessage({ action: "command", command: "stop" });
    updateStatus("Riproduzione fermata", 'success');
    updatePauseBtnState(false);
    hideLoader();
});

// DOWNLOAD
document.getElementById('downloadBtn').addEventListener('click', () => {
    updateStatus("Download in corso...", 'processing');
    chrome.runtime.sendMessage({ action: "download" });
    setTimeout(() => updateStatus("Download avviato", 'success'), 1000);
});

// PDF
const pdfBtn = document.getElementById('pdfBtn');
const pdfInput = document.getElementById('pdfInput');

pdfBtn.addEventListener('click', () => {
    pdfInput.click();
});

pdfInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const fileName = file.name;
    const fileSize = (file.size / 1024 / 1024).toFixed(2);
    
    updateStatus(`Caricando: ${fileName}`, 'processing');
    showLoader("Conversione file...");
    
    const reader = new FileReader();
    reader.onload = (event) => {
        chrome.runtime.sendMessage({
            action: "read_pdf_base64",
            base64: event.target.result,
            filename: file.name,
            mode: modeSelect.value,
            speed: speedSelect.value
        });
        
        updateStatus(`File inviato (${fileSize} MB)`, 'success');
        hideLoader();
        
        setTimeout(() => {
            updateStatus("Chiudo popup...", 'processing');
            setTimeout(() => window.close(), 800);
        }, 1500);
    };
    
    reader.onerror = () => {
        updateStatus("Errore lettura file", 'error');
        hideLoader();
    };
    
    reader.readAsDataURL(file);
});

// VOLUME - CORRETTO
document.getElementById('volSlider').addEventListener('change', (e) => {
    const value = e.target.value;
    volValue.textContent = `${value}%`;
    
    // Invia il comando al server usando il formato corretto
    chrome.runtime.sendMessage({ 
        action: "command", 
        command: "volume",
        data: { volume: parseInt(value) }
    });
});

// SEEK - CORRETTO
document.getElementById('backBtn').addEventListener('click', () => {
    chrome.runtime.sendMessage({ 
        action: "command", 
        command: "seek", 
        data: { seconds: -10 } 
    });
    updateStatus("Indietro 10s", 'success');
});

document.getElementById('fwdBtn').addEventListener('click', () => {
    chrome.runtime.sendMessage({ 
        action: "command", 
        command: "seek", 
        data: { seconds: 10 } 
    });
    updateStatus("Avanti 10s", 'success');
});