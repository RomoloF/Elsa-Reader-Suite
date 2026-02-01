import os
import sys
import shutil

def main():
    # Se riceve un argomento, usa quella cartella, altrimenti la corrente
    directory = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    
    mapping = {
        '.pdf': 'Documenti_PDF',
        '.docx': 'Documenti_Word',
        '.txt': 'Testi',
        '.mb': 'Testi_MB',
        '.mp3': 'Audio_Elsa',
        '.wav': 'Audio_Raw'
    }
    
    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)
        if os.path.isfile(file_path):
            ext = os.path.splitext(filename)[1].lower()
            if ext in mapping:
                dest_dir = os.path.join(directory, mapping[ext])
                os.makedirs(dest_dir, exist_ok=True)
                shutil.move(file_path, os.path.join(dest_dir, filename))
                print(f"Spostato: {filename} -> {mapping[ext]}")

if __name__ == "__main__":
    main()
