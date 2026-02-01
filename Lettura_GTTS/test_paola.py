import requests

url = "http://localhost:5002/speak"
payload = {
    "text": "Ciao Romolo, sono Paola. Adesso uso uno script dedicato per parlarti, così evitiamo ogni errore di battitura nel terminale. Mi senti bene adesso?"
}

try:
    response = requests.post(url, json=payload)
    print(f"Stato invio: {response.json()}")
except Exception as e:
    print(f"Errore: {e}")
