# AI LaTeX Report Generator  
### Projet – Ingénierie de Prompting

## 📌 Présentation
Ce projet est une plateforme web permettant de générer automatiquement des **rapports académiques professionnels**  
(**PFE, PFA, rapport de stage, mémoire**) en **LaTeX**, à partir d’une **description textuelle libre** fournie par l’utilisateur.

Le projet met en œuvre les concepts de **l’ingénierie de prompting** pour transformer une description non structurée en un document académique structuré et compilé en **PDF**.

---

## 🧠 Principe (Pipeline de Prompting)

Description libre
↓
Prompt engineering
↓
Structure JSON (chapitres / sections / contenu)
↓
Génération LaTeX
↓
Compilation PDF


L’utilisateur peut modifier librement la structure générée avant la production finale du rapport.

---

## 🛠️ Technologies utilisées

- **Python 3.12**
- **Flask** (backend web)
- **HTML / CSS / Bootstrap** (interface)
- **LaTeX (pdflatex)** – via MiKTeX
- **Ollama** (LLM local gratuit)
- **Prompt Engineering**
- **Git / GitHub**

> L’IA est exécutée **localement**, sans API payante ni dépendance cloud.

---

## 🎥 Démonstration

- 📹 Vidéo d’utilisation :  
  `demo/video_how_to_use`

- 📸 Captures d’écran (si disponibles) :  
  `demo/screenshots/`

---

## ⚙️ Prérequis

- Windows 10 / 11  
- Python **3.12** recommandé  
- Connexion Internet (uniquement pour l’installation initiale)

---

## 📄 Installation de LaTeX (MiKTeX)

1. Télécharger MiKTeX :  
   https://miktex.org/download

2. Installer MiKTeX  
3. Pendant l’installation, activer :  
   **Install missing packages automatically = Yes**

4. Vérifier l’installation :
   ```powershell
   pdflatex --version

🤖 Installation de l’IA locale (Ollama)

Télécharger Ollama :
https://ollama.com

Installer Ollama (Windows)

Télécharger un modèle (recommandé) :

ollama pull llama3:latest


Vérifier les modèles installés :

ollama list


Tester rapidement :

ollama run llama3:latest "Say hello"


Ollama lance automatiquement un serveur local sur
http://localhost:11434

🐍 Installation du projet (Python / Flask)

Ouvrir PowerShell dans le dossier du projet

Créer un environnement virtuel :

py -3.12 -m venv .venv


Activer l’environnement :

.\.venv\Scripts\Activate.ps1


Installer les dépendances :

pip install -r requirements.txt

▶️ Lancer l’application
python app.py


Puis ouvrir dans le navigateur :

http://127.0.0.1:5000


Structure du projet
.
├── app.py
├── README.md
├── requirements.txt
├── templates/
├── static/
├── latex_template/
├── demo/
│   └── video_how_to_use
├── output/          (généré automatiquement)
└── .venv/           (environnement virtuel)
