import os
import subprocess
import threading
import fitz
import docx
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from gtts import gTTS
import tempfile
import sys
import io
import time

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

last_mp3_path = None
last_mp3_size = 0 
is_generating = False 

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
            # Chiudi processo precedente se esiste
            if self.process:
                try:
                    self.process.terminate()
                    self.process.wait(timeout=2)
                except:
                    pass
            
            # Avvia nuovo processo
            self.process = subprocess.Popen(
                ['mpg123', '-o', 'pulse', '-R'],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=0
            )
            print("✓ Player mpg123 avviato")
        except Exception as e:
            print(f"✗ Errore avvio mpg123: {e}")

    def send_cmd(self, cmd):
        if self.process and self.process.poll() is None:
            try:
                self.process.stdin.write(cmd + "\n")
                self.process.stdin.flush()
                return True
            except Exception as e:
                print(f"✗ Errore comando: {e}")
                return False
        else:
            self.start_player()
            return False

    def play(self, filepath):
        if os.path.exists(filepath):
            print(f"▶ Riproduco: {filepath}")
            self.send_cmd(f"L {filepath}")
            self.send_cmd("V 100")
        else:
            print(f"✗ File non trovato: {filepath}")

    def stop(self):
        self.send_cmd("S")

    def pause(self):
        self.send_cmd("P")

    def volume(self, val):
        self.send_cmd(f"V {val}")
        
    def seek(self, seconds):
        sign = "+" if seconds > 0 else ""
        self.send_cmd(f"J {sign}{seconds}s")

# ISTANZA GLOBALE
player = ElsaPlayer()

def generate_audio_file(text, mode, speed=1.0):
    global last_mp3_path, last_mp3_size
    try:
        prefix = f"elsa_{mode}_"
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3', prefix=prefix) as mp3_fp:
            mp3_name = mp3_fp.name

        if mode == 'online':
            tts = gTTS(text=text[:5000], lang='it')
            tts.save(mp3_name)
            print(f"✓ Audio gTTS generato: {mp3_name}")
        else:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as wav_fp:
                wav_name = wav_fp.name
            my_env = os.environ.copy()
            my_env["LD_LIBRARY_PATH"] = PIPER_DIR + ":" + my_env.get("LD_LIBRARY_PATH", "")
            length_scale = str(1.0 / float(speed))
            
            result = subprocess.run([PIPER_EXE, '--model', PIPER_MODEL, '--output_file', wav_name, '--length-scale', length_scale], 
                           input=text, text=True, check=True, env=my_env, timeout=120)
            
            subprocess.run(['ffmpeg', '-y', '-i', wav_name, mp3_name], 
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            if os.path.exists(wav_name): os.remove(wav_name)
            print(f"✓ Audio Piper generato: {mp3_name}")
        
        last_mp3_path = mp3_name
        last_mp3_size = round(os.path.getsize(mp3_name) / (1024 * 1024), 2)
        return mp3_name
    except Exception as e:
        print(f"✗ ERRORE generazione audio: {e}")
        return None

@app.route('/status', methods=['GET', 'OPTIONS'])
def get_status():
    if request.method == 'OPTIONS': return jsonify({}), 200
    return jsonify({"is_generating": is_generating, "size_mb": last_mp3_size})

@app.route('/speak', methods=['POST', 'OPTIONS'])
def speak():
    if request.method == 'OPTIONS': return jsonify({}), 200
    data = request.json
    text, mode, speed = data.get('text', ''), data.get('mode', 'offline'), float(data.get('speed', 1.0))
    
    print(f"🎤 Richiesta audio: {text[:30]}... ({mode})")
    
    if text:
        def task():
            global is_generating
            is_generating = True
            try:
                player.stop()
                mp3 = generate_audio_file(text, mode, speed)
                if mp3: 
                    time.sleep(0.5)  # Breve pausa
                    player.play(mp3)
                    print(f"✅ Audio in riproduzione")
                else:
                    print("❌ Nessun file generato")
            except Exception as e:
                print(f"❌ Errore task: {e}")
            finally:
                is_generating = False
        threading.Thread(target=task).start()
        return jsonify({"status": "started"})
    return jsonify({"status": "error"}), 400

@app.route('/stop', methods=['POST', 'OPTIONS'])
def stop():
    if request.method == 'OPTIONS': return jsonify({}), 200
    player.stop()
    print("⏹ Audio fermato")
    return jsonify({"status": "stopped"})

@app.route('/pause', methods=['POST', 'OPTIONS'])
def pause():
    if request.method == 'OPTIONS': return jsonify({}), 200
    player.pause()
    print("⏸ Pausa/Riprendi")
    return jsonify({"status": "toggled"})

@app.route('/volume', methods=['POST', 'OPTIONS'])
def volume():
    if request.method == 'OPTIONS': return jsonify({}), 200
    data = request.json or {}
    vol = data.get('volume', 100)
    player.volume(vol)
    print(f"🔊 Volume: {vol}%")
    return jsonify({"status": "volume_set", "volume": vol})

@app.route('/seek', methods=['POST', 'OPTIONS'])
def seek():
    if request.method == 'OPTIONS': return jsonify({}), 200
    data = request.json or {}
    seconds = data.get('seconds', 0)
    player.seek(seconds)
    print(f"⏩ Seek: {seconds}s")
    return jsonify({"status": "seeked", "seconds": seconds})

@app.route('/download', methods=['GET'])
def download():
    if last_mp3_path and os.path.exists(last_mp3_path):
        return send_file(last_mp3_path, as_attachment=True, download_name="elsa_lettura.mp3")
    return jsonify({"error": "Nessun file audio disponibile"}), 404

if __name__ == '__main__':
    print("🚀 ELSA SERVER PRO STARTING...")
    print(f"📁 Piper: {PIPER_EXE}")
    print(f"🎙️ Modello: {PIPER_MODEL}")
    print("🌐 Server: http://127.0.0.1:5006")
    print("=" * 50)
    app.run(host='127.0.0.1', port=5006, threaded=True)