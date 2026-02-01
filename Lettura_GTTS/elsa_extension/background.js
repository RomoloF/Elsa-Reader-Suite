const SERVER_URL = "http://127.0.0.1:5006";

// 1. Crea la voce nel menu contestuale
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "elsa-read-context",
    title: "Elsa: Leggi Pagina o Selezione",
    contexts: ["page", "selection"]
  });
});

// 2. Ascolta il click sul menu contestuale
chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId === "elsa-read-context") {
    const text = info.selectionText || "";
    if (text) {
      sendToElsa(text);
    } else {
      chrome.scripting.executeScript({
        target: { tabId: tab.id },
        func: () => document.body.innerText
      }, (results) => {
        if (results && results[0]) sendToElsa(results[0].result);
      });
    }
  }
});

// 3. Ascolta messaggi dal Popup
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === "speak") {
    sendToElsa(message.text, message.mode, message.speed);
    sendResponse({ status: "sent" });
  } else if (message.action === "command") {
    // Per stop, pause, volume, ecc.
    fetch(`${SERVER_URL}/${message.command}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(message.data || {})
    }).catch(err => console.error("Errore comando Elsa:", err));
    sendResponse({ status: "sent" });
  } else if (message.action === "download") {
    chrome.downloads.download({
      url: `${SERVER_URL}/download`,
      filename: "elsa_lettura.mp3"
    });
    sendResponse({ status: "downloading" });
  } else if (message.action === "read_pdf_base64") {
    handlePdfUpload(message.base64, message.filename, message.mode, message.speed);
    sendResponse({ status: "processing" });
  }
  return true; 
});

async function handlePdfUpload(base64Data, filename, mode, speed) {
  try {
    // Converti Base64 in Blob
    const res = await fetch(base64Data);
    const blob = await res.blob();
    
    const formData = new FormData();
    formData.append('file', blob, filename);
    formData.append('mode', mode);
    formData.append('speed', speed);

    const response = await fetch(`${SERVER_URL}/read_pdf`, {
      method: 'POST',
      body: formData
    });
    console.log("PDF inviato con successo dal background");
  } catch (err) {
    console.error("Errore upload PDF dal background:", err);
  }
}

// Funzione centralizzata per inviare al server
function sendToElsa(text, mode = null, speed = null) {
  chrome.storage.local.get(['elsaMode', 'elsaSpeed'], (result) => {
    const finalMode = mode || result.elsaMode || 'offline';
    const finalSpeed = speed || result.elsaSpeed || 1.0;
    console.log(`Invio a Elsa (${finalMode} @ ${finalSpeed}x):`, text.substring(0, 50));
    
    fetch(`${SERVER_URL}/speak`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        text: text,
        mode: finalMode,
        speed: parseFloat(finalSpeed)
      })
    })
    .then(r => console.log("Risposta server ok"))
    .catch(err => console.error("Errore connessione server Elsa:", err));
  });
}