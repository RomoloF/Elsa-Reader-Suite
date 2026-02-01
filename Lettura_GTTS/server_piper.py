import os
import subprocess
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS
import tempfile

app = Flask(__name__)
CORS(app)

# Percorsi Piper
PIPER_DIR = os.path.join(os.getcwd(), "piper/piper")
PIPER_EXE = os.path.join(PIPER_DIR, "piper")
PIPER_MODEL = os.path.join(os.getcwd(), "piper/it_IT-paola-medium.onnx")

class ElsaPlayer:
    def __init__(self):
        self.process = None
        self.start_player()

    def start_player(self):
        try:
            # Forziamo l'output su pulse per evitare silenzio in modalità remota
            self.process = subprocess.Popen(
                ['mpg123', '-o', 'pulse', '-R'],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                text=True,
                bufsize=0
            )
            print("   -> Player Piper (mpg123 su PulseAudio) pronto.")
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

player = ElsaPlayer()

def speak_task(text):
    print(f"Generazione PIPER (Alta Qualità) per: {text[:30]}...")
    try:
        player.stop()
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as wav_fp:
            wav_name = wav_fp.name
        
        # Prepariamo l'ambiente per includere le librerie di Piper
        my_env = os.environ.copy()
        my_env["LD_LIBRARY_PATH"] = PIPER_DIR + ":" + my_env.get("LD_LIBRARY_PATH", "")
        
        command = [
            PIPER_EXE,
            '--model', PIPER_MODEL,
            '--output_file', wav_name
        ]
        
        subprocess.run(command, input=text, text=True, check=True, env=my_env)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as mp3_fp:
            mp3_name = mp3_fp.name
            
        subprocess.run(['ffmpeg', '-y', '-i', wav_name, mp3_name], 
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        
        print(f"Riproduzione Piper: {mp3_name}")
        player.play(mp3_name)
        
        if os.path.exists(wav_name):
            os.remove(wav_name)
            
    except Exception as e:
        print(f"Errore generazione Piper: {e}")

@app.route('/speak', methods=['POST'])
def speak():
    data = request.json
    text = data.get('text', '')
    if text:
        threading.Thread(target=speak_task, args=(text,)).start()
        return jsonify({"status": "started_piper"})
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

if __name__ == '__main__':
    print("==================================================")
    print("   SERVER ELSA PIPER v1.0 (OFFLINE ALTA QUALITÀ)")
    print("   Porta: 5002 | Voce: Paola (Femminile)")
    print("==================================================")
    app.run(host='0.0.0.0', port=5002)
