import requests
import sys

def parla(testo):
    url = "http://localhost:5002/speak"
    try:
        requests.post(url, json={"text": testo})
    except Exception as e:
        print(f"Errore: Assicurati che server_piper.py sia attivo. ({e})")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        testo_da_leggere = " ".join(sys.argv[1:])
        parla(testo_da_leggere)
    else:
        print("Uso: python3 parla.py 'Testo da leggere'")
