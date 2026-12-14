# 🤖 AI Desktop Agent - Live Monitor & Office Automation

[![Ollama Supported](https://img.shields.io/badge/Ollama-Required-orange?style=flat-square&logo=ollama)](https://ollama.com)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python)](https://www.python.org/)

An intelligent, privacy-first Windows Desktop agent built with **Python**, **CustomTkinter**, and powered locally by **Ollama**. It monitors your desktop in real-time, organizes clutter, and automates document creation.

---

## 💡 Perché Ollama? (Privacy & Potenza Locale)

A differenza dei comuni assistenti che inviano i tuoi file e dati sensibili a server cloud esterni, questo agente è progettato secondo la filosofia **Privacy-First**. 

Utilizza **Ollama** per far girare un modello di Intelligenza Artificiale avanzato (consigliato: `gemma4:e4b` o simili) **direttamente sulla CPU/GPU del tuo computer**. 
- 🔒 **100% Locale:** Nessun dato, nome file, documento o traccia audio lascerà mai il tuo PC.
- 💸 **Nessun Costo di API:** Non serve alcuna chiave di licenza a pagamento o abbonamento mensile a servizi cloud.

---

## 🇮🇹 Funzionalità Principali

- **🟢 Monitoraggio in Tempo Reale:** Intercetta istantaneamente qualsiasi file o cartella salvata sul Desktop (grazie a `watchdog`).
- **📁 Smistamento AI Avanzato:** Analizza i nomi degli elementi tramite i modelli locali di Ollama e li organizza in macro-categorie (*Sviluppo, Video, Documenti, Installer*).
- **📝 Office Automation (Word):** Digita un argomento nella barra dell'interfaccia e l'agente genererà uno script o una tesina completa, salvandola e aprendo in automatico **Microsoft Word**.
- **⚠️ Gestore Setup Intelligente:** Riconosce gli installer `.exe/.msi`, mostrando un popup che ti chiede se vuoi avviare l'installazione prima di archiviarli.

---

## 🛠️ Requisiti e Installazione

### 1. Installare e Configurare Ollama
Il software richiede che Ollama sia installato sul sistema operativo:
1. Scarica e installa Ollama dal sito ufficiale: [ollama.com](https://ollama.com).
2. Apri il tuo terminale (Prompt dei comandi o PowerShell) e scarica il modello locale ottimizzato per questo agente eseguendo:
```bash
   ollama run gemma4:e4b

## ☕ Sostieni il progetto

Se questo strumento ti è utile, puoi offrirmi un caffè: mi aiuta a continuare a sviluppare.

[![Sostienimi su Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/screemerss)

## 📄 Licenza

Rilasciato con [licenza MIT](LICENSE). Di **screemerssoftware**.
