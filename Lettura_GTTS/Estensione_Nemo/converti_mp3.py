import sys
import requests
import os
import time

def main():
    if len(sys.argv) < 2:
        sys.exit(1)
    
    file_path = sys.argv[1]
    base_dir = os.path.dirname(file_path)
    file_name = os.path.splitext(os.path.basename(file_path))[0]
    output_path = os.path.join(base_dir, f"{file_name}.mp3")
    
    url_read = "http://127.0.0.1:5005/read_pdf"
    url_status = "http://127.0.0.1:5005/status"
    url_download = "http://127.0.0.1:5005/download"
    
    try:
        # 1. Invia il file
        with open(file_path, 'rb') as f:
            files = {'file': f}
            requests.post(url_read, files=files, data={'mode': 'offline', 'speed': '1.0'})
        
        # 2. Aspetta che finisca (Polling)
        while True:
            time.sleep(1)
            status = requests.get(url_status).json()
            if not status.get("is_generating", True):
                break
        
        # 3. Scarica
        response = requests.get(url_download)
        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                f.write(response.content)
            print(f"File salvato: {output_path}")
            
    except Exception as e:
        print(f"Errore: {e}")

if __name__ == "__main__":
    main()
