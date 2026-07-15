#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🧹 Nettoyeur de fichiers vides et doublons - Application Graphique
Version: 1.0 Professionnel
Avec intégration VirusTotal
"""

import os
import sys
import hashlib
import json
import time
import threading
import urllib.request
import urllib.error
from datetime import datetime
from tkinter import *
from tkinter import ttk, filedialog, messagebox, scrolledtext

# ======================== CONFIGURATION ========================
VIRUSTOTAL_API_KEY = "YOUR_API_KEY_HERE"
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB

# ======================== CLASSE PRINCIPALE ========================
class FileCleanerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🧹 Nettoyeur de fichiers - Version Professionnelle")
        self.root.geometry("1000x750")
        self.root.configure(bg='#1a1a2e')
        
        # Variables
        self.folder_path = StringVar()
        self.scan_empty = BooleanVar(value=True)
        self.scan_duplicates = BooleanVar(value=True)
        self.scan_virus = BooleanVar(value=True)
        self.auto_delete = BooleanVar(value=False)
        self.is_running = False
        self.files_found = []
        self.hash_dict = {}
        self.lock = threading.Lock()
        
        # Charger la clé API
        self.load_api_key()
        
        # Créer l'interface
        self.create_widgets()
        
    def load_api_key(self):
        """Charger la clé API depuis config.json"""
        config_file = "config.json"
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    global VIRUSTOTAL_API_KEY
                    api_key = config.get('api_key', '')
                    if api_key and api_key != "YOUR_API_KEY_HERE":
                        VIRUSTOTAL_API_KEY = api_key
            except:
                pass
                
    def create_widgets(self):
        """Créer tous les widgets de l'interface"""
        
        # Style personnalisé
        style = ttk.Style()
        style.theme_use('clam')
        
        # ===== Frame principal =====
        main_frame = Frame(self.root, bg='#1a1a2e')
        main_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # ===== Titre =====
        title = Label(main_frame, text="🧹 Nettoyeur de fichiers vides et doublons",
                      font=('Arial', 20, 'bold'), fg='#e94560', bg='#1a1a2e')
        title.pack(pady=(0, 5))
        
        subtitle = Label(main_frame, text="Avec intégration VirusTotal",
                         font=('Arial', 12), fg='#b2bec3', bg='#1a1a2e')
        subtitle.pack(pady=(0, 20))
        
        # ===== Sélection du dossier =====
        folder_frame = Frame(main_frame, bg='#1a1a2e')
        folder_frame.pack(fill=X, pady=5)
        
        Label(folder_frame, text="📁 Dossier :", font=('Arial', 11),
              fg='#e0e0e0', bg='#1a1a2e').pack(side=LEFT, padx=(0, 10))
        
        self.folder_entry = Entry(folder_frame, textvariable=self.folder_path,
                                   font=('Arial', 10), bg='#2d3436', fg='#e0e0e0',
                                   relief=FLAT, width=60)
        self.folder_entry.pack(side=LEFT, fill=X, expand=True, padx=(0, 10))
        
        browse_btn = Button(folder_frame, text="Parcourir", 
                           command=self.browse_folder,
                           bg='#e94560', fg='white', font=('Arial', 10, 'bold'),
                           relief=FLAT, padx=20, pady=8, cursor='hand2')
        browse_btn.pack(side=RIGHT)
        
        # ===== Options =====
        options_frame = Frame(main_frame, bg='#1a1a2e')
        options_frame.pack(fill=X, pady=15)
        
        # Créer un style pour les Checkbuttons
        self.create_checkbutton(options_frame, "🔍 Fichiers vides", self.scan_empty, 0)
        self.create_checkbutton(options_frame, "🔍 Doublons", self.scan_duplicates, 1)
        self.create_checkbutton(options_frame, "🛡️ Virus (VirusTotal)", self.scan_virus, 2)
        self.create_checkbutton(options_frame, "🗑️ Supprimer automatiquement", self.auto_delete, 3)
        
        # ===== Boutons =====
        btn_frame = Frame(main_frame, bg='#1a1a2e')
        btn_frame.pack(fill=X, pady=10)
        
        self.start_btn = Button(btn_frame, text="▶️ Démarrer l'analyse",
                               command=self.start_scan,
                               bg='#00b894', fg='white', font=('Arial', 12, 'bold'),
                               relief=FLAT, padx=30, pady=10, cursor='hand2')
        self.start_btn.pack(side=LEFT, padx=(0, 10))
        
        self.stop_btn = Button(btn_frame, text="⏹️ Arrêter",
                              command=self.stop_scan,
                              bg='#2d3436', fg='white', font=('Arial', 12, 'bold'),
                              relief=FLAT, padx=30, pady=10, cursor='hand2',
                              state=DISABLED)
        self.stop_btn.pack(side=LEFT, padx=(0, 10))
        
        self.clear_btn = Button(btn_frame, text="🗑️ Effacer",
                               command=self.clear_results,
                               bg='#636e72', fg='white', font=('Arial', 12, 'bold'),
                               relief=FLAT, padx=30, pady=10, cursor='hand2')
        self.clear_btn.pack(side=LEFT)
        
        # ===== Barre de progression =====
        progress_frame = Frame(main_frame, bg='#1a1a2e')
        progress_frame.pack(fill=X, pady=10)
        
        self.progress_var = DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                           maximum=100, length=400, style="TProgressbar")
        self.progress_bar.pack(fill=X)
        
        # ===== Statut =====
        self.status_label = Label(main_frame, text="⏳ Prêt à commencer",
                                  font=('Arial', 10), fg='#b2bec3', bg='#1a1a2e')
        self.status_label.pack(pady=5)
        
        # ===== Liste des résultats =====
        result_frame = Frame(main_frame, bg='#1a1a2e')
        result_frame.pack(fill=BOTH, expand=True, pady=10)
        
        Label(result_frame, text="📋 Fichiers détectés :",
              font=('Arial', 11, 'bold'), fg='#dfe6e9', bg='#1a1a2e').pack(anchor=W)
        
        self.result_text = scrolledtext.ScrolledText(result_frame,
                                                     bg='#2d3436', fg='#e0e0e0',
                                                     font=('Consolas', 10),
                                                     relief=FLAT, height=15)
        self.result_text.pack(fill=BOTH, expand=True)
        
        # Configurer les tags pour les couleurs
        self.result_text.tag_configure('empty', foreground='#fdcb6e')
        self.result_text.tag_configure('duplicate', foreground='#74b9ff')
        self.result_text.tag_configure('virus', foreground='#ff7675')
        self.result_text.tag_configure('info', foreground='#b2bec3')
        self.result_text.tag_configure('title', foreground='#e94560', font=('Arial', 10, 'bold'))
        
        # ===== Statistiques =====
        self.stats_label = Label(main_frame, text="📊 Total: 0 | Vides: 0 | Doublons: 0 | Virus: 0",
                                 font=('Arial', 10), fg='#b2bec3', bg='#1a1a2e')
        self.stats_label.pack(pady=5)
        
        # Barre d'état en bas
        self.status_bar = Label(self.root, text="Prêt", 
                               bg='#2d3436', fg='#b2bec3', 
                               font=('Arial', 9), anchor=W, padx=10)
        self.status_bar.pack(side=BOTTOM, fill=X)
        
    def create_checkbutton(self, parent, text, variable, col):
        """Créer un Checkbutton stylisé"""
        frame = Frame(parent, bg='#1a1a2e')
        frame.grid(row=0, column=col, padx=10, sticky=W)
        
        cb = Checkbutton(frame, text=text, variable=variable,
                        bg='#1a1a2e', fg='#e0e0e0', selectcolor='#1a1a2e',
                        font=('Arial', 10), cursor='hand2')
        cb.pack()
        
    def browse_folder(self):
        """Ouvrir la boîte de dialogue pour sélectionner un dossier"""
        folder = filedialog.askdirectory(title="Sélectionner un dossier à analyser")
        if folder:
            self.folder_path.set(folder)
            
    def compute_hash(self, filepath, chunk_size=8192):
        """Calculer l'empreinte SHA-256"""
        try:
            sha256 = hashlib.sha256()
            with open(filepath, 'rb') as f:
                while chunk := f.read(chunk_size):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except:
            return None
            
    def check_virustotal(self, file_hash):
        """Vérifier avec VirusTotal"""
        if not VIRUSTOTAL_API_KEY or VIRUSTOTAL_API_KEY == "YOUR_API_KEY_HERE":
            return {"status": "warning", "message": "Clé API non configurée"}
        try:
            url = f"https://www.virustotal.com/api/v3/files/{file_hash}"
            req = urllib.request.Request(url)
            req.add_header('x-apikey', VIRUSTOTAL_API_KEY)
            
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read().decode('utf-8'))
                stats = data.get('data', {}).get('attributes', {}).get('last_analysis_stats', {})
                malicious = stats.get('malicious', 0)
                suspicious = stats.get('suspicious', 0)
                
                if malicious > 0 or suspicious > 0:
                    return {"status": "danger", "message": f"⚠️ Virus: {malicious}, Suspect: {suspicious}"}
                return {"status": "safe", "message": "✅ Sécurisé"}
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {"status": "unknown", "message": "Non trouvé dans VirusTotal"}
            return {"status": "error", "message": f"Erreur HTTP: {e.code}"}
        except:
            return {"status": "error", "message": "Erreur de connexion"}
            
    def scan_files(self):
        """Analyser les fichiers dans un thread séparé"""
        self.is_running = True
        self.files_found = []
        self.hash_dict = {}
        self.files_processed = 0
        self.total_files = 0
        
        root_path = self.folder_path.get()
        
        # Compter les fichiers
        for root, dirs, files in os.walk(root_path):
            if not self.is_running:
                return
            self.total_files += len(files)
            
        if self.total_files == 0:
            self.root.after(0, self.update_status, "Aucun fichier trouvé")
            self.root.after(0, self.scan_finished)
            return
            
        # Analyser les fichiers
        for root, dirs, files in os.walk(root_path):
            if not self.is_running:
                break
            for file in files:
                if not self.is_running:
                    break
                    
                filepath = os.path.join(root, file)
                self.files_processed += 1
                
                progress = int((self.files_processed / self.total_files) * 100)
                self.root.after(0, self.update_progress, progress)
                self.root.after(0, self.update_status, f"Analyse: {file}")
                
                try:
                    size = os.path.getsize(filepath)
                    
                    # Fichiers vides
                    if self.scan_empty.get() and size == 0:
                        info = {'path': filepath, 'type': 'empty', 'size': size}
                        self.files_found.append(info)
                        self.root.after(0, self.add_result, info)
                        continue
                    
                    # Doublons et virus
                    if self.scan_duplicates.get() and size > 0 and size <= MAX_FILE_SIZE:
                        file_hash = self.compute_hash(filepath)
                        if file_hash:
                            with self.lock:
                                if file_hash in self.hash_dict:
                                    info = {'path': filepath, 'type': 'duplicate', 'size': size,
                                           'hash': file_hash}
                                    self.files_found.append(info)
                                    self.root.after(0, self.add_result, info)
                                    continue
                                else:
                                    self.hash_dict[file_hash] = filepath
                            
                            # VirusTotal
                            if self.scan_virus.get():
                                vt_result = self.check_virustotal(file_hash)
                                if vt_result.get('status') == 'danger':
                                    info = {'path': filepath, 'type': 'virus', 'size': size,
                                           'hash': file_hash, 'virus_msg': vt_result.get('message')}
                                    self.files_found.append(info)
                                    self.root.after(0, self.add_result, info)
                                    
                except Exception as e:
                    pass
                    
                time.sleep(0.001)
                
        self.root.after(0, self.scan_finished)
        
    def start_scan(self):
        """Démarrer l'analyse"""
        folder = self.folder_path.get().strip()
        if not folder or not os.path.exists(folder):
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un dossier valide!")
            return
            
        # Vider les résultats
        self.result_text.delete(1.0, END)
        self.files_found = []
        self.progress_var.set(0)
        
        # Désactiver les boutons
        self.start_btn.config(state=DISABLED)
        self.stop_btn.config(state=NORMAL)
        self.clear_btn.config(state=DISABLED)
        self.status_bar.config(text="⏳ Analyse en cours...")
        
        # Lancer l'analyse dans un thread
        thread = threading.Thread(target=self.scan_files)
        thread.daemon = True
        thread.start()
        
    def stop_scan(self):
        """Arrêter l'analyse"""
        self.is_running = False
        self.status_bar.config(text="⏹️ Analyse arrêtée")
        self.stop_btn.config(state=DISABLED)
        self.start_btn.config(state=NORMAL)
        self.clear_btn.config(state=NORMAL)
        
    def scan_finished(self):
        """Analyse terminée"""
        self.is_running = False
        self.start_btn.config(state=NORMAL)
        self.stop_btn.config(state=DISABLED)
        self.clear_btn.config(state=NORMAL)
        
        # Supprimer automatiquement si coché
        if self.auto_delete.get() and self.files_found:
            deleted = 0
            for info in self.files_found:
                try:
                    if os.path.exists(info['path']):
                        os.remove(info['path'])
                        deleted += 1
                except:
                    pass
            self.status_bar.config(text=f"✅ {deleted} fichiers supprimés")
        
        # Mettre à jour les statistiques
        self.update_stats()
        
        self.status_bar.config(text="✅ Analyse terminée")
        self.update_status("✅ Analyse terminée")
        
    def update_progress(self, value):
        """Mettre à jour la barre de progression"""
        self.progress_var.set(value)
        
    def update_status(self, message):
        """Mettre à jour le statut"""
        self.status_label.config(text=f"⏳ {message}")
        self.status_bar.config(text=message[:60])
        
    def add_result(self, info):
        """Ajouter un résultat à la liste"""
        path = info['path']
        size = info['size']
        ftype = info['type']
        
        # Formater la taille
        if size < 1024:
            size_str = f"{size} o"
        elif size < 1048576:
            size_str = f"{size/1024:.1f} Ko"
        else:
            size_str = f"{size/1048576:.1f} Mo"
        
        # Icônes et couleurs
        icons = {'empty': '📄', 'duplicate': '📋', 'virus': '🦠'}
        tags = {'empty': 'empty', 'duplicate': 'duplicate', 'virus': 'virus'}
        
        icon = icons.get(ftype, '📁')
        tag = tags.get(ftype, 'info')
        
        # Texte
        text = f"{icon} {os.path.basename(path)} | {size_str} | {ftype.upper()}"
        if info.get('virus_msg'):
            text += f" | {info.get('virus_msg')}"
        text += "\n"
        
        # Insérer dans le texte
        self.result_text.insert(END, text, tag)
        self.result_text.see(END)
        
        # Mettre à jour les statistiques
        self.update_stats()
        
    def update_stats(self):
        """Mettre à jour les statistiques"""
        empty = sum(1 for f in self.files_found if f['type'] == 'empty')
        duplicate = sum(1 for f in self.files_found if f['type'] == 'duplicate')
        virus = sum(1 for f in self.files_found if f['type'] == 'virus')
        total = len(self.files_found)
        
        self.stats_label.config(text=f"📊 Total: {total} | Vides: {empty} | Doublons: {duplicate} | Virus: {virus}")
        
    def clear_results(self):
        """Effacer les résultats"""
        self.result_text.delete(1.0, END)
        self.files_found = []
        self.progress_var.set(0)
        self.stats_label.config(text="📊 Total: 0 | Vides: 0 | Doublons: 0 | Virus: 0")
        self.status_label.config(text="⏳ Prêt à commencer")
        self.status_bar.config(text="Prêt")

# ======================== MAIN ========================
if __name__ == '__main__':
    root = Tk()
    app = FileCleanerApp(root)
    root.mainloop()
