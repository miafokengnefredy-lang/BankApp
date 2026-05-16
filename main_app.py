#!/usr/bin/env python3
"""
BANKING SYSTEM - Application Unifiée
"""
import sys
import os
import threading
import socket
import time
import subprocess

# === CRITIQUE : Ajouter les chemins AVANT tout import ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import tkinter as tk
from tkinter import ttk, messagebox

# Imports locaux
from server.database import BankDatabase
from server.user_manager import UserManager
from common.protocols import MessageProtocol
from server.main_server import BankServer
from client.network_client import NetworkClient
from client.gui import BankClientGUI

class SplashScreen:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("BANKING SYSTEM")
        self.root.geometry("500x400")
        self.root.configure(bg='#0a0a0a')
        self.root.overrideredirect(True)
        
        w, h = 500, 400
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f'{w}x{h}+{x}+{y}')
        
        canvas = tk.Canvas(self.root, bg='#0a0a0a', highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        canvas.create_rectangle(1, 1, w-1, h-1, outline='#D4AF37', width=2)
        
        canvas.create_text(w//2, 100, text="🏦", font=('Helvetica', 50))
        canvas.create_text(w//2, 165, text="BANKING", font=('Helvetica', 24, 'bold'), fill='white')
        canvas.create_text(w//2, 195, text="SYSTEM", font=('Helvetica', 24, 'bold'), fill='#D4AF37')
        canvas.create_line(100, 220, 400, 220, fill='#D4AF37', width=1)
        
        self.progress_text = canvas.create_text(w//2, 280, text="Démarrage du serveur...",
                                                font=('Helvetica', 10), fill='#B0B0B0')
        self.progress_bar = canvas.create_rectangle(50, 310, 50, 325, fill='#D4AF37', outline='')
        canvas.create_rectangle(50, 310, 450, 325, outline='#333333', width=1)
        self.status_text = canvas.create_text(w//2, 360, text="Initialisation...",
                                              font=('Helvetica', 8), fill='#666666')
        
        self.canvas = canvas
        self.w = w
        
        self.root.after(500, self.start_all)
    
    def update_progress(self, percent, text, status=""):
        bar_width = int(400 * (percent / 100))
        self.canvas.coords(self.progress_bar, 50, 310, 50 + bar_width, 325)
        self.canvas.itemconfig(self.progress_text, text=text)
        if status:
            self.canvas.itemconfig(self.status_text, text=status)
        self.root.update()
    
    def start_all(self):
        def run():
            self.root.after(0, lambda: self.update_progress(10, "Base de données...", "Création des tables"))
            time.sleep(0.3)
            db = BankDatabase()
            
            self.root.after(0, lambda: self.update_progress(30, "Admin...", "admin / admin123456"))
            time.sleep(0.2)
            user_manager = UserManager(db)
            
            self.root.after(0, lambda: self.update_progress(50, "Serveur...", "Vérification port 5555"))
            subprocess.run(['pkill', '-f', 'main_server.py'], capture_output=True)
            time.sleep(0.5)
            
            self.root.after(0, lambda: self.update_progress(70, "Démarrage serveur...", "0.0.0.0:5555"))
            
            self.server = BankServer(host='0.0.0.0', port=5555)
            server_thread = threading.Thread(target=self._start_server, daemon=True)
            server_thread.start()
            time.sleep(1.5)
            
            self.root.after(0, lambda: self.update_progress(90, "Finalisation...", "Lancement interface"))
            time.sleep(0.5)
            
            self.root.after(0, lambda: self.update_progress(100, "Prêt !", "BANKING SYSTEM v1.0"))
            time.sleep(0.3)
            
            self.root.after(0, self.launch_main)
        
        threading.Thread(target=run, daemon=True).start()
    
    def _start_server(self):
        try:
            self.server.start()
        except OSError as e:
            if "Address already in use" in str(e):
                print("⚠️ Port déjà utilisé")
            else:
                raise
    
    def launch_main(self):
        self.root.destroy()
        
        client = NetworkClient()
        client.connect_to_server('127.0.0.1', 5555)
        
        gui = BankClientGUI(client)
        gui.run()

if __name__ == '__main__':
    print("=" * 50)
    print("🏦 BANKING SYSTEM")
    print("=" * 50)
    
    splash = SplashScreen()
    splash.root.mainloop()
