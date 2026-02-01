from gtts import gTTS
import subprocess
import os
import time

print("1. Test Generazione Audio...")
try:
    tts = gTTS(text="Ciao Romolo, questo è un test audio.", lang='it')
    tts.save("test_audio.mp3")
    print("   Generazione OK: File test_audio.mp3 creato.")
except Exception as e:
    print(f"   ERRORE Generazione: {e}")
    exit()

print("2. Test Riproduzione (mpg123)...")
try:
    # Provo a riprodurre esattamente come fa il server
    process = subprocess.Popen(
        ['mpg123', 'test_audio.mp3'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    stdout, stderr = process.communicate()
    
    if process.returncode == 0:
        print("   Riproduzione completata (dovresti aver sentito l'audio).")
    else:
        print(f"   ERRORE Riproduzione (codice {process.returncode})")
        print(f"   Output errore: {stderr.decode()}")

except Exception as e:
    print(f"   ERRORE Lancio Player: {e}")

# Pulizia
if os.path.exists("test_audio.mp3"):
    os.remove("test_audio.mp3")
