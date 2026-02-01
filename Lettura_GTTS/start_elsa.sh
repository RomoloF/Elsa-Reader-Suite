#!/bin/bash
# Attendi 10 secondi che la rete sia pronta
sleep 10

# Uccidi eventuali istanze vecchie per evitare conflitti sulla porta 5000
pkill -f "server.py"
fuser -k 5000/tcp

# Vai nella cartella corretta
cd /home/romolo/Scrivania/gemini-corrector/Lettura_GTTS/

# Avvia il server in background e salva i log in un file nascosto (per debug se serve)
python3 server.py > elsa_server.log 2>&1 &
