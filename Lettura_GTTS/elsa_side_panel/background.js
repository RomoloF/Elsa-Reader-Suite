const SERVER_URL = "http://127.0.0.1:5006";

// Permetti l'apertura del side panel cliccando sull'icona dell'azione
chrome.sidePanel
  .setPanelBehavior({ openPanelOnActionClick: true })
  .catch((error) => console.error(error));

// 1. Menu contestuale
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "elsa-read-context",
    title: "Elsa: Leggi Pagina o Selezione",
    contexts: ["page", "selection"]
  });
});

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

// 2. Ascolta messaggi dal Panel
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === "speak") {
    sendToElsa(message.text, message.mode, message.speed)
      .then(() => sendResponse({ status: "done" }))
      .catch(() => sendResponse({ status: "error" }));
    return true; 
  } else if (message.action === "command") {
    fetch(`${SERVER_URL}/${message.command}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(message.data || {})
    }).then(() => sendResponse({ status: "ok" }));
    return true;
  } else if (message.action === "download") {
    chrome.downloads.download({ url: `${SERVER_URL}/download`, filename: "elsa_audio.mp3" });
    sendResponse({ status: "ok" });
  } else if (message.action === "read_pdf_base64") {
    handlePdfUpload(message.base64, message.filename, message.mode, message.speed)
      .then(() => sendResponse({ status: "done" }))
      .catch(() => sendResponse({ status: "error" }));
    return true;
  }
  return true; 
});

async function handlePdfUpload(base64Data, filename, mode, speed) {
  try {
    const res = await fetch(base64Data);
    const blob = await res.blob();
    const formData = new FormData();
    formData.append('file', blob, filename);
    formData.append('mode', mode);
    formData.append('speed', speed);
    
    await fetch(`${SERVER_URL}/read_pdf`, { method: 'POST', body: formData });
  } catch (err) {
    console.error("Errore upload PDF:", err);
  }
}

async function sendToElsa(text, mode = null, speed = null) {
  // Avvisiamo il pannello di far girare la clessidra
  chrome.runtime.sendMessage({ action: "start_loader", text: "Generazione audio..." }).catch(() => {});

  return new Promise((resolve, reject) => {
    chrome.storage.local.get(['elsaMode', 'elsaSpeed'], async (result) => {
      const finalMode = mode || result.elsaMode || 'offline';
      const finalSpeed = speed || result.elsaSpeed || 1.0;
      try {
        const response = await fetch(`${SERVER_URL}/speak`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text: text, mode: finalMode, speed: parseFloat(finalSpeed) })
        });
        const data = await response.json();
        resolve(data);
      } catch (err) {
        console.error("Errore Elsa:", err);
        reject(err);
      }
    });
  });
}
