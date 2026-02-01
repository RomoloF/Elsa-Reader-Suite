import os
import subprocess
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS
import tempfile

app = Flask(__name__)
CORS(app)

# Classe per gestire il player in modo persistente (identica all'originale)
class ElsaPlayer:
    def __init__(self):
        self.process = None
        self.start_player()

    def start_player(self):
        try:
            self.process = subprocess.Popen(
                ['mpg123', '-R'],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                text=True,
                bufsize=0
            )
            print("   -> Player Offline (mpg123) avviato.")
        except Exception as e:
            print(f"!!! Errore avvio mpg123: {e}")

    def send_cmd(self, cmd):
        if self.process and self.process.poll() is None:
            try:
                self.process.stdin.write(cmd + "\n")
                self.process.stdin.flush()
                return True
            except Exception as e:
                print(f"Errore invio comando: {e}")
        else:
            self.start_player()
            return False

    def play(self, filepath):
        self.send_cmd(f"L {filepath}")

    def stop(self):
        self.send_cmd("S")

    def pause(self):
        self.send_cmd("P")

    def volume(self, val):
        self.send_cmd(f"V {val}")

    def seek(self, seconds):
        sign = "+" if seconds > 0 else ""
        self.send_cmd(f"J {sign}{seconds}s")

player = ElsaPlayer()

def speak_task(text):
    print(f"Generazione OFFLINE per: {text[:30]}...")
    try:
        player.stop()
        
        # 1. Genera WAV con espeak-ng
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as wav_fp:
            wav_name = wav_fp.name
        
        subprocess.run(['espeak-ng', '-v', 'it', '-w', wav_name, text], check=True)
        
        # 2. Converti in MP3 (o formato compatibile mpg123) per mantenere i controlli
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as mp3_fp:
            mp3_name = mp3_fp.name
            
        # Usiamo ffmpeg per la conversione rapida
        subprocess.run(['ffmpeg', '-y', '-i', wav_name, mp3_name], 
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        
        print(f"Riproduzione offline: {mp3_name}")
        player.play(mp3_name)
        
        # Pulizia file temporaneo WAV (l'MP3 serve per la riproduzione)
        if os.path.exists(wav_name):
            os.remove(wav_name)
            
    except Exception as e:
        print(f"Errore generazione offline: {e}")

@app.route('/speak', methods=['POST'])
def speak():
    data = request.json
    text = data.get('text', '')
    if text:
        threading.Thread(target=speak_task, args=(text,)).start()
        return jsonify({"status": "started_offline"})
    return jsonify({"status": "error"}), 400

@app.route('/stop', methods=['POST'])
def stop():
    player.stop()
    return jsonify({"status": "stopped"})

@app.route('/pause', methods=['POST'])
def pause():
    player.pause()
    return jsonify({"status": "toggled"})

@app.route('/volume', methods=['POST'])
def volume():
    vol = request.json.get('volume', 100)
    player.volume(vol)
    return jsonify({"status": "vol_set", "vol": vol})

@app.route('/seek', methods=['POST'])
def seek():
    sec = request.json.get('seconds', 0)
    player.seek(sec)
    return jsonify({"status": "seeked", "seconds": sec})

if __name__ == '__main__':
    print("==================================================")
    print("   SERVER ELSA OFFLINE v1.0")
    print("   Porta: 5001 | Motore: espeak-ng")
    print("==================================================")
    app.run(host='0.0.0.0', port=5001)
