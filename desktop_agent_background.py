import customtkinter as ctk
import ollama
import threading
import os
import shutil
import re
from pathlib import Path
from datetime import datetime
import subprocess
import time

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Configurazione interfaccia grafica
ctk.set_appearance_mode("Dark")  
ctk.set_default_color_theme("blue")

DESKTOP_PATH = Path.home() / "Desktop"
CATEGORIE_VALIDE = ["Produzione_Video_e_Asset", "Progetti_Sviluppo", "Documenti_e_Fatture", "Archivi_e_Installer", "Varie"]

class DesktopHandler(FileSystemEventHandler):
    def __init__(self, app_callback):
        self.app_callback = app_callback
        self.estensioni_ignore = ['.tmp', '.crdownload', '.part', '.download']

    def on_created(self, event):
        path_elemento = Path(event.src_path)
        if path_elemento.name.startswith('.') or path_elemento.name in CATEGORIE_VALIDE or path_elemento.name.lower() == "desktop.ini":
            return
        if path_elemento.suffix.lower() in self.estensioni_ignore:
            return
            
        time.sleep(1.5)
        if path_elemento.exists():
            threading.Thread(target=self.app_callback, args=(path_elemento,), daemon=True).start()

class DesktopAgentBackgroundApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("⚙️ AI Desktop Agent - Live Monitor & Office Automation")
        self.geometry("780x640")
        
        # --- INTERFACCIA GRAFICA ---
        self.title_label = ctk.CTkLabel(self, text="🤖 Agente Desktop Avanzato", font=ctk.CTkFont(size=20, weight="bold"))
        self.title_label.pack(padx=20, pady=(15, 5))

        self.status_label = ctk.CTkLabel(self, text="🟢 MONITORAGGIO LIVE & STRUMENTI OFFICE ATTIVI", text_color="#58FF6D", font=ctk.CTkFont(size=13, weight="bold"))
        self.status_label.pack(padx=20, pady=5)

        # Console Log centrale
        self.log_text = ctk.CTkTextbox(self, text_color="#A9FFB2", font=ctk.CTkFont(size=12))
        self.log_text.pack(padx=20, pady=10, fill="both", expand=True)
        self.log_text.insert("1.0", f"[SISTEMA] In ascolto su: {DESKTOP_PATH}\nScegli la modalità operativa, inserisci l'argomento e premi invio.\n\n")

        # --- PANNELLO DELLE OPZIONI DI CONFIGURAZIONE COMANDO ---
        self.options_frame = ctk.CTkFrame(self)
        self.options_frame.pack(padx=20, pady=5, fill="x")

        self.mode_label = ctk.CTkLabel(self.options_frame, text="Tipo di Operazione:", font=ctk.CTkFont(size=12, weight="bold"))
        self.mode_label.pack(padx=10, pady=5, side="left")

        # Dropdown aggiornato con la modalità Video esplicita
        self.mode_menu = ctk.CTkOptionMenu(self.options_frame, values=[
            "Automazione Standard (AI decide)", 
            "Crea Struttura Video (Cartelle)",
            "Scrivi Tesina (Word)", 
            "Scrivi Script YouTube (Word)", 
            "Scrivi Articolo Blog (Word)",
            "Inizializza Progetto Codice"
        ], command=self.cambia_placeholder)
        self.mode_menu.pack(padx=10, pady=5, side="left")

        # --- SEZIONE INFERIORE: INPUT TESTUALE ---
        self.cmd_frame = ctk.CTkFrame(self)
        self.cmd_frame.pack(padx=20, pady=(5, 15), fill="x")
        
        self.cmd_entry = ctk.CTkEntry(self.cmd_frame, placeholder_text="Inserisci l'argomento o il comando...", width=520)
        self.cmd_entry.pack(padx=10, pady=10, side="left", fill="x", expand=True)
        self.cmd_entry.bind("<Return>", lambda event: self.start_execute_command())
        
        self.cmd_btn = ctk.CTkButton(self.cmd_frame, text="Esegui", width=120, command=self.start_execute_command)
        self.cmd_btn.pack(padx=10, pady=10, side="right")

        # --- AVVIO OBSERVER (WATCHDOG) ---
        self.observer = Observer()
        self.handler = DesktopHandler(self.processa_nuovo_elemento)
        self.observer.schedule(self.handler, str(DESKTOP_PATH), recursive=False)
        self.observer.start()
        
        self.protocol("WM_DELETE_WINDOW", self.chiudi_app)

    def log(self, testo):
        self.after(0, lambda: self.log_text.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] {testo}\n"))
        self.after(0, lambda: self.log_text.see("end"))

    def cambia_placeholder(self, scelta):
        if "Word" in scelta or "Tesina" in scelta:
            self.cmd_entry.configure(placeholder_text="Inserisci l'argomento del documento (es: I buchi neri, Storia di Roma)...")
        elif "Codice" in scelta:
            self.cmd_entry.configure(placeholder_text="Inserisci il nome del progetto (es: bot_instagram, script_excel)...")
        elif "Video" in scelta:
            self.cmd_entry.configure(placeholder_text="Inserisci il nome del video/short (es: Short_Automazione_Excel)...")
        else:
            self.cmd_entry.configure(placeholder_text="Es: Prepara cartella per video su automazione excel...")

    def start_execute_command(self):
        comando = self.cmd_entry.get().strip()
        if not comando:
            return
        
        self.cmd_entry.delete(0, "end")
        self.cmd_btn.configure(state="disabled", text="Esecuzione...")
        
        scelta_menu = self.mode_menu.get()
        self.log(f"🧠 Modalità attiva: [{scelta_menu}] - Input: '{comando}'")
        
        threading.Thread(target=self.instrada_comando, args=(comando, scelta_menu), daemon=True).start()

    def instrada_comando(self, comando_utente, scelta_menu):
        try:
            if "Word" in scelta_menu or "Scrivi Tesina" in scelta_menu or "Script YouTube" in scelta_menu or "Articolo Blog" in scelta_menu:
                tipo_documento = "Tesina"
                max_tokens = 800
                
                if "Script" in scelta_menu: 
                    tipo_documento = "Script per Canale YouTube (Focalizzato sul brand ProduttivitaAI)"
                    max_tokens = 450
                if "Articolo" in scelta_menu: 
                    tipo_documento = "Articolo Informativo di Blog"
                    max_tokens = 600
                
                self.genera_documento_word(comando_utente, tipo_documento, max_tokens)
                
            elif "Codice" in scelta_menu:
                argomento_pulito = comando_utente.replace(" ", "_").strip()
                self.crea_struttura_codice(argomento_pulito)
                
            elif "Video" in scelta_menu:
                argomento_pulito = comando_utente.replace(" ", "_").strip()
                self.crea_struttura_video(argomento_pulito)
                
            else:
                prompt = (
                    f"L'utente ha scritto questo comando: '{comando_utente}'.\n"
                    "Capisci l'intento ed estrai l'argomento. Rispondi SOLO in questo formato:\n"
                    "VIDEO|Nome_Cartella o CODICE|Nome_Progetto o WORD|Argomento o AZIONE|PULISCI"
                )
                res = ollama.generate(model='gemma4:e4b', prompt=prompt, options={"temperature": 0.1, "num_predict": 30})
                risposta = re.sub(r"<think>.*?</think>", "", res['response'], flags=re.DOTALL).strip().split('\n')[-1].strip()

                if "|" in risposta:
                    intento, argomento = risposta.split("|", 1)
                    argomento_pulito = argomento.replace(" ", "_").strip()
                    
                    if intento == "WORD":
                        self.genera_documento_word(argomento, "Tesina Generale", 600)
                    elif intento == "VIDEO":
                        self.crea_struttura_video(argomento_pulito)
                    elif intento == "CODICE":
                        self.crea_struttura_codice(argomento_pulito)
                    elif intento == "AZIONE" and argomento_pulito == "PULISCI":
                        self.log("🧹 Avvio pulizia straordinaria del Desktop...")
                        self.forza_pulizia_desktop()
                else:
                    self.log("🤔 Intento non chiaro. Prova a selezionare la modalità esatta dal menu sopra.")
                    
        except Exception as e:
            self.log(f"❌ Errore instradamento: {e}")
        finally:
            self.after(0, lambda: self.cmd_btn.configure(state="normal", text="Esegui"))

    def genera_documento_word(self, argomento, tipo_documento, max_tokens):
        self.log(f"📝 L'agente sta generando un documento [{tipo_documento}] su: '{argomento}'...")
        
        prompt_contenuto = (
            f"Sei un copywriter e autore professionista. Scrivi un testo strutturato, approfondito e completo tipo '{tipo_documento}' incentrato su: '{argomento}'.\n"
            "Il testo deve essere in ITALIANO. Strutturalo obbligatoriamente con paragrafi, titoli e dettagli informativi avanzati.\n"
            "Restituisci direttamente il testo, senza preamboli, introduzioni artificiali o commenti personali."
        )
        
        try:
            res = ollama.generate(model='gemma4:e4b', prompt=prompt_contenuto, options={"temperature": 0.3, "num_predict": max_tokens})
            testo_generato = re.sub(r"<think>.*?</think>", "", res['response'], flags=re.DOTALL).strip()
            
            try:
                import docx
                doc = docx.Document()
                righe = testo_generato.split('\n')
                titolo_impostato = False
                
                for riga in righe:
                    riga_pulita = riga.strip()
                    if not riga_pulita: continue
                    if not titolo_impostato and (riga_pulita.startswith('#') or len(riga_pulita) < 60):
                        doc.add_heading(riga_pulita.replace('#', '').strip(), level=1)
                        titolo_impostato = True
                    elif riga_pulita.startswith('##') or (len(riga_pulita) < 40 and riga_pulita.endswith(':')):
                        doc.add_heading(riga_pulita.replace('#', '').strip(), level=2)
                    else:
                        doc.add_paragraph(riga_pulita)
                
                prefix = tipo_documento.split()[0].replace("(", "").replace(")", "")
                nome_file = f"{prefix}_{argomento.replace(' ', '_')[:30]}.docx"
                file_path = DESKTOP_PATH / nome_file
                doc.save(str(file_path))
                
            except ImportError:
                self.log("⚠️ Libreria 'python-docx' assente. Salvo in formato Rich Text (.rtf)...")
                prefix = tipo_documento.split()[0]
                nome_file = f"{prefix}_{argomento.replace(' ', '_')[:30]}.rtf"
                file_path = DESKTOP_PATH / nome_file
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(testo_generato)
            
            self.log(f"✅ Documento creato con successo: '{nome_file}'")
            self.log(f"🚀 Lancio automatico di Microsoft Word...")
            os.startfile(str(file_path))
            
        except Exception as e:
            self.log(f"❌ Errore durante la scrittura di Word: {e}")

    def crea_struttura_video(self, nome_video):
        base_dir = DESKTOP_PATH / "Produzione_Video_e_Asset" / nome_video
        subfolders = ["01_Clip_Grezze", "02_Audio_e_Voiceover", "03_Script_e_Prompt", "04_Esportazioni_Finali"]
        try:
            base_dir.mkdir(parents=True, exist_ok=True)
            for sub in subfolders:
                (base_dir / sub).mkdir(exist_ok=True)
            self.log(f"✅ Struttura video creata in Produzione_Video_e_Asset: '{nome_video}'")
        except Exception as e:
            self.log(f"❌ Errore creazione cartelle video: {e}")

    def crea_struttura_codice(self, nome_progetto):
        base_dir = DESKTOP_PATH / "Progetti_Sviluppo" / nome_progetto
        try:
            base_dir.mkdir(parents=True, exist_ok=True)
            with open(base_dir / "main.py", "w", encoding="utf-8") as f:
                f.write("#!/usr/bin/env python\n# -*- coding: utf-8 -*-\n\ndef main():\n    print('Hello World da Screemer Software!')\n\nif __name__ == '__main__':\n    main()\n")
            self.log(f"💻 Progetto codice inizializzato in: '{nome_progetto}'")
        except Exception as e:
            self.log(f"❌ Errore inizializzazione codice: {e}")

    def forza_pulizia_desktop(self):
        elementi = [f for f in DESKTOP_PATH.iterdir() if not f.name.startswith('.') and f.name not in CATEGORIE_VALIDE and f.name.lower() != "desktop.ini" and f.name != "Report_Pulizia_Desktop.txt"]
        if not elementi:
            self.log("Il Desktop è già pulito.")
            return
        for el in elementi:
            self.processa_nuovo_elemento(el)

    def processa_nuovo_elemento(self, path_elemento):
        nome = path_elemento.name
        tipo = "Cartella" if path_elemento.is_dir() else "File"
        is_setup = not path_elemento.is_dir() and path_elemento.suffix.lower() in ['.exe', '.msi'] and any(x in nome.lower() for x in ['setup', 'install', 'update', 'win'])

        if is_setup:
            self.gestisci_setup(path_elemento)
        else:
            self.smista_con_ai(path_elemento, tipo)

    def gestisci_setup(self, path_elemento):
        self.log(f"⚠️ Rilevato installer: '{path_elemento.name}'")
        def mostra_popup():
            popup = ctk.CTkToplevel(self)
            popup.title("Rilevato Setup")
            popup.geometry("400x180")
            popup.attributes("-topmost", True)
            
            lbl = ctk.CTkLabel(popup, text=f"Vuoi avviare l'installazione di:\n'{path_elemento.name}'?", font=ctk.CTkFont(size=13))
            lbl.pack(padx=10, pady=15)
            
            def rispondi_si():
                popup.destroy()
                try:
                    subprocess.Popen(str(path_elemento), shell=True)
                except Exception as e:
                    print(e)
                self.esegui_spostamento(path_elemento, "Archivi_e_Installer")

            def rispondi_no():
                popup.destroy()
                self.esegui_spostamento(path_elemento, "Archivi_e_Installer")

            btn_si = ctk.CTkButton(popup, text="Sì, Avvia", fg_color="green", command=rispondi_si)
            btn_si.pack(side="left", padx=20, pady=10)
            btn_no = ctk.CTkButton(popup, text="No, Archivia", fg_color="red", command=rispondi_no)
            btn_no.pack(side="right", padx=20, pady=10)

        self.after(0, mostra_popup)

    def smista_con_ai(self, path_elemento, tipo_str):
        nome = path_elemento.name
        prompt = (
            f"Analizza '{nome}' ({tipo_str}). Decidi la categoria e rispondi SOLO con il nome esatto:\n"
            "- Produzione_Video_e_Asset\n- Progetti_Sviluppo\n- Documenti_e_Fatture\n- Archivi_e_Installer\n- Varie"
        )
        try:
            res = ollama.generate(model='gemma4:e4b', prompt=prompt, options={"temperature": 0.1, "num_predict": 25})
            categoria = re.sub(r"<think>.*?</think>", "", res['response'], flags=re.DOTALL).strip().split('\n')[-1].replace("- ", "").strip()
            if categoria not in CATEGORIE_VALIDE:
                categoria = "Varie"
            self.esegui_spostamento(path_elemento, categoria)
        except Exception as e:
            print(e)

    def esegui_spostamento(self, path_elemento, categoria):
        if not path_elemento.exists():
            return
        dest_dir = DESKTOP_PATH / categoria
        dest_dir.mkdir(exist_ok=True)
        try:
            shutil.move(str(path_elemento), str(dest_dir / path_elemento.name))
            self.log(f"📁 Spostato '{path_elemento.name}' in ➡️ [{categoria}]")
        except Exception as e:
            print(e)

    def chiudi_app(self):
        self.observer.stop()
        self.observer.join()
        self.destroy()

if __name__ == "__main__":
    app = DesktopAgentBackgroundApp()
    app.mainloop()