#!/bin/bash

echo "--- Installazione dipendenze di sistema per Elsa Reader ---"

# Aggiornamento repository
sudo apt-get update

# Installazione programmi audio e conversioni
sudo apt-get install -y ffmpeg mpg123 mpv python3-tk

# Installazione dipendenze per Piper (se non presenti)
sudo apt-get install -y libespeak-ng-dev

# Installazione librerie Python
echo "--- Installazione librerie Python ---"
pip install -r requirements.txt

echo "--- Configurazione completata! ---"
echo "Assicurati che il server sia avviato con: ./start_elsa_pro.sh"
