import sys
import os
import requests
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

SERVER_URL = "http://localhost:5006"

class ElsaNemoApp:
    def __init__(self, root, action, target_path):
        self.root = root
        self.action = action
        self.target_path = target_path
        self.is_paused = False
        
        self.root.title("Elsa Reader Control")
        self.root.geometry("500x450")
        self.root.configure(bg="#2c3e50")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Main.TFrame", background="#2c3e50")
        style.configure("Header.TLabel", background="#2c3e50", foreground="#ecf0f1", font=("Helvetica", 12, "bold"))
        style.configure("Sub.TLabel", background="#2c3e50", foreground="#bdc3c7", font=("Helvetica", 9))
        
        self.main_frame = ttk.Frame(self.root, style="Main.TFrame", padding="20")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(self.main_frame, text=action.upper(), style="Header.TLabel").pack()
        ttk.Label(self.main_frame, text=f"File: {os.path.basename(target_path)}", style="Sub.TLabel", wraplength=400).pack(pady=5)
        
        self.progress = ttk.Progressbar(self.main_frame, mode='indeterminate', length=400)
        self.progress.pack(pady=10)
        self.progress.start(15)
        
        # CONTROLLI AUDIO (Slider Velocità Istantanea)
        self.ctrl_frame = tk.Frame(self.main_frame, bg="#34495e", padx=10, pady=10)
        self.ctrl_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(self.ctrl_frame, text="Velocità:", bg="#34495e", fg="white", font=("Helvetica", 9, "bold")).pack(side=tk.LEFT)
        self.speed_var = tk.DoubleVar(value=1.0)
        self.speed_slider = tk.Scale(self.ctrl_frame, from_=0.5, to=2.0, resolution=0.1, 
                                     orient=tk.HORIZONTAL, variable=self.speed_var,
                                     bg="#34495e", fg="white", highlightthickness=0, 
                                     length=250, troughcolor="#2c3e50",
                                     command=self.update_speed_instant) # CHIAMA AGGIORNAMENTO ISTANTANEO
        self.speed_slider.pack(side=tk.LEFT, padx=10)
        
        self.status_text = tk.Text(self.main_frame, height=6, width=60, 
                                   state='disabled', font=("DejaVu Sans Mono", 9), 
                                   bg="#1a252f", fg="#2ecc71", padx=10, pady=10)
        self.status_text.pack(pady=10)
        
        self.btn_frame = tk.Frame(self.main_frame, bg="#2c3e50")
        self.btn_frame.pack(fill=tk.X, pady=5)
        
        self.btn_pause = tk.Button(self.btn_frame, text="PAUSA", command=self.toggle_pause,
                                   bg="#f39c12", fg="white", font=("Helvetica", 9, "bold"),
                                   relief="flat", width=12, pady=5, cursor="hand2")
        self.btn_pause.pack(side=tk.LEFT, padx=20)
        
        self.btn_close = tk.Button(self.btn_frame, text="STOP & CHIUDI", command=self.on_closing,
                                   bg="#e74c3c", fg="white", font=("Helvetica", 9, "bold"),
                                   relief="flat", width=12, pady=5, cursor="hand2")
        self.btn_close.pack(side=tk.RIGHT, padx=20)

        threading.Thread(target=self.run_task, daemon=True).start()

    def update_speed_instant(self, val):
        """Invia la velocità al server istantaneamente"""
        try:
            requests.post(f"{SERVER_URL}/speed", json={"speed": float(val)})
        except: pass

    def log(self, message):
        self.status_text.config(state='normal')
        self.status_text.insert(tk.END, f"[*] {message}\n")
        self.status_text.see(tk.END)
        self.status_text.config(state='disabled')

    def toggle_pause(self):
        try:
            requests.post(f"{SERVER_URL}/pause")
            self.is_paused = not self.is_paused
            self.btn_pause.config(text="RIPRENDI" if self.is_paused else "PAUSA",
                                  bg="#3498db" if self.is_paused else "#f39c12")
        except: pass

    def on_closing(self):
        try: requests.post(f"{SERVER_URL}/stop")
        except: pass
        self.root.destroy()

    def run_task(self):
        try:
            if self.action == "leggi":
                with open(self.target_path, 'rb') as f:
                    files = {'file': f}
                    requests.post(f"{SERVER_URL}/read_pdf", files=files, data={'mode': 'offline', 'speed': str(self.speed_var.get())})
                self.wait_for_server("Generazione audio...")
                self.log("Sto parlando... 🔊")
            elif self.action == "converti_mp3":
                with open(self.target_path, 'rb') as f:
                    files = {'file': f}
                    requests.post(f"{SERVER_URL}/read_pdf", files=files, data={'mode': 'offline', 'speed': str(self.speed_var.get())})
                self.wait_for_server("Conversione...")
                res = requests.get(f"{SERVER_URL}/download")
                output_path = os.path.splitext(self.target_path)[0] + ".mp3"
                with open(output_path, 'wb') as f: f.write(res.content)
                self.log(f"SALVATO: {os.path.basename(output_path)}")
            
            self.progress.stop()
            self.progress.config(mode='determinate', value=100)
            self.btn_close.config(text="CHIUDI", bg="#27ae60")
        except Exception as e:
            self.log(f"ERRORE: {e}")

    def wait_for_server(self, msg):
        self.log(msg)
        while True:
            time.sleep(1)
            if not self.root.winfo_exists(): break
            try:
                res = requests.get(f"{SERVER_URL}/status").json()
                if not res.get("is_generating", True): break
            except: break

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(1)
    root = tk.Tk()
    app = ElsaNemoApp(root, sys.argv[1], sys.argv[2])
    root.mainloop()
