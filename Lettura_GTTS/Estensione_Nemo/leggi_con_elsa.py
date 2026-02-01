import sys
import requests
import os

def main():
    if len(sys.argv) < 2:
        sys.exit(1)
    
    file_path = sys.argv[1]
    url = "http://127.0.0.1:5005/read_pdf"
    
    try:
        with open(file_path, 'rb') as f:
            files = {'file': f}
            data = {'mode': 'offline', 'speed': '1.0'}
            response = requests.post(url, files=files, data=data)
            
        if response.status_code == 200:
            print("Lettura avviata con successo!")
        else:
            print(f"Errore server: {response.status_code}")
    except Exception as e:
        print(f"Errore connessione: {e}")

if __name__ == "__main__":
    main()
