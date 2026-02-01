#!/bin/bash
# Pulisce la porta 5002
fuser -k 5002/tcp 2>/dev/null

# Vai nella cartella del progetto
cd /home/romolo/Scrivania/gemini-corrector/Lettura_GTTS/

# Avvia il server Piper in background
python3 server_piper.py > piper_server.log 2>&1 &

echo "==========================================="
echo "   ELSA PIPER (OFFLINE) AVVIATO"
echo "   Porta: 5002 | Log: piper_server.log"
echo "==========================================="
