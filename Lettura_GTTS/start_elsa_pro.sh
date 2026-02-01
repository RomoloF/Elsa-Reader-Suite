#!/bin/bash
# Attendi che il sistema sia pronto
sleep 5

# Chiudi eventuali istanze precedenti sulle porte vecchie e quella nuova
fuser -k 5006/tcp 2>/dev/null
fuser -k 5005/tcp 2>/dev/null
fuser -k 5000/tcp 2>/dev/null

# Vai nella cartella corretta
cd /home/romolo/Scrivania/gemini-corrector/Lettura_GTTS/

# Avvia il server Elsa Pro stabile sulla porta 5006
nohup python3 server_elsa_pro.py > elsa_server.log 2>&1 &
