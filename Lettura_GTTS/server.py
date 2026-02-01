import os
import subprocess
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS
from gtts import gTTS
import tempfile

app = Flask(__name__)
CORS(app)

# Classe per gestire il player in modo persistente
class ElsaPlayer:
    def __init__(self):
        self.process = None
        self.start_player()

    def start_player(self):
        # Avvia mpg123 in modalità Remote Control (-R)
        try:
            self.process = subprocess.Popen(
                ['mpg123', '-R'],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL, # Ignoriamo output per pulizia
                stderr=subprocess.DEVNULL,
                text=True,
                bufsize=0 # Unbuffered per invio immediato comandi
            )
            print("   -> Player mpg123 avviato in background.")
        except Exception as e:
            print(f"!!! Errore avvio mpg123: {e}")

    def send_cmd(self, cmd):
        if self.process and self.process.poll() is None:
            try:
                # Scriviamo il comando nel tubo stdin del processo
                self.process.stdin.write(cmd + "\n")
                self.process.stdin.flush()
                return True
            except Exception as e:
                print(f"Errore invio comando: {e}")
        else:
            print("Player morto, riavvio...")
            self.start_player()
            return False

    def play(self, filepath):
        # L comando carica e suona un file
        self.send_cmd(f"L {filepath}")

    def stop(self):
        self.send_cmd("S")

    def pause(self):
        self.send_cmd("P")

    def volume(self, val):
        self.send_cmd(f"V {val}")

    def seek(self, seconds):
        # J salta avanti/indietro. Es: J -10s o J +10s
        sign = "+" if seconds > 0 else ""
        self.send_cmd(f"J {sign}{seconds}s")

# Istanza globale
player = ElsaPlayer()

def speak_task(text):
    print(f"Generazione audio per: {text[:30]}...")
    try:
        player.stop() # Ferma eventuale audio corrente
        
        # Pulizia testo e generazione
        tts = gTTS(text=text[:5000], lang='it')
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
            temp_filename = fp.name
            tts.save(temp_filename)
        
        print(f"Riproduzione file: {temp_filename}")
        player.play(temp_filename)
        
        # Nota: Non cancelliamo subito il file perché mpg123 lo sta leggendo in background.
        # In un sistema reale servirebbe una gestione della cache pulizia periodica.
            
    except Exception as e:
        print(f"Errore generazione: {e}")

@app.route('/speak', methods=['POST'])
def speak():
    data = request.json
    text = data.get('text', '')
    if text:
        threading.Thread(target=speak_task, args=(text,)).start()
        return jsonify({"status": "started"})
    return jsonify({"status": "error"}), 400

@app.route('/stop', methods=['POST'])
def stop():
    player.stop()
    return jsonify({"status": "stopped"})

@app.route('/pause', methods=['POST'])
def pause():
    player.pause()
    # mpg123 non ci dice lo stato facilmente in modalità R semplice, 
    # quindi il frontend gestirà il toggle grafico, noi eseguiamo solo.
    return jsonify({"status": "toggled"})

@app.route('/volume', methods=['POST'])
def volume():
    vol = data = request.json.get('volume', 100)
    player.volume(vol)
    return jsonify({"status": "vol_set", "vol": vol})

@app.route('/seek', methods=['POST'])
def seek():
    sec = request.json.get('seconds', 0)
    player.seek(sec)
    return jsonify({"status": "seeked", "seconds": sec})

if __name__ == '__main__':
    print("==================================================")
    print("   SERVER ELSA v6.0 (Full Control Mode)")
    print("   Supporta: Indietro, Avanti, Volume, Stop")
    print("==================================================")
    app.run(host='0.0.0.0', port=5000)
