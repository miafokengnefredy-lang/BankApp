# 📥 Guide d'importation dans VS Code

## Méthode 1: Ouvrir le dossier (Recommandé)

### Windows
1. Ouvrez **VS Code**
2. Cliquez sur **File** → **Open Folder**
3. Naviguez vers `/home/mkf-pop/Bureau/bank_system`
4. Cliquez **Select Folder**

### Mac/Linux
1. Ouvrez VS Code
2. Appuyez sur **Ctrl+K Ctrl+O** (ou **Cmd+K Cmd+O** sur Mac)
3. Naviguez vers `~/Bureau/bank_system`
4. Cliquez **Open**

---

## Méthode 2: Ligne de commande (Rapide)

### Tous les OS:
```bash
cd /home/mkf-pop/Bureau/bank_system
code .
```

---

## ⚙️ Configuration VS Code pour ce projet

### Extensions recommandées

Installez ces extensions dans VS Code:

1. **Python** (Microsoft)
   - Fournit: IntelliSense, debugging, linting
   - ID: `ms-python.python`

2. **Pylance** (Microsoft)
   - Fournit: Type hints, analyse statique
   - ID: `ms-python.vscode-pylance`

3. **Python Docstring Generator**
   - Fournit: Auto-génération de docstrings
   - ID: `njpwerner.autodocstring`

4. **Error Lens**
   - Fournit: Affichage des erreurs inline
   - ID: `usernamehw.errorlens`

### Installation des extensions:
```
Ctrl+Shift+X (ou Cmd+Shift+X sur Mac)
Recherchez chaque extension et cliquez Install
```

---

## 🔧 Configuration Python

### Créer un environnement virtuel dans VS Code

1. **Ouvrez le terminal** intégré: **Ctrl+`** (backtick)

2. **Créez l'environnement virtuel:**
```bash
python3 -m venv venv
```

3. **Activez-le:**
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

4. **Installez les dépendances:**
```bash
pip install -r requirements.txt
```

5. **VS Code devrait détecter automatiquement l'env venv**

### Configuration `.vscode/settings.json`

Créez le fichier `.vscode/settings.json`:

```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.linting.pylintArgs": [
        "--max-line-length=100"
    ],
    "python.formatting.provider": "black",
    "python.formatting.blackArgs": [
        "--line-length",
        "100"
    ],
    "editor.formatOnSave": true,
    "editor.rulers": [100],
    "files.exclude": {
        "**/__pycache__": true,
        "**/*.pyc": true,
        ".venv": true,
        "*.egg-info": true
    },
    "search.exclude": {
        "**/.venv": true,
        "**/venv": true,
        "**/__pycache__": true
    },
    "[python]": {
        "editor.defaultFormatter": "ms-python.python",
        "editor.formatOnSave": true
    }
}
```

---

## ▶️ Configuration pour le debugging

### Créer `.vscode/launch.json`

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Serveur Bancaire",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/server/main_server.py",
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}"
        },
        {
            "name": "Python: Client Bancaire",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/client/main_client.py",
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}"
        },
        {
            "name": "Python: Tests",
            "type": "python",
            "request": "launch",
            "module": "unittest",
            "args": [
                "discover",
                "-s",
                "tests",
                "-p",
                "test_*.py",
                "-v"
            ],
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}"
        }
    ]
}
```

### Utiliser le debugging:

1. Ouvrez un fichier Python
2. Mettez des **breakpoints** (clic sur la ligne)
3. Appuyez sur **F5** ou cliquez sur **Run**
4. Sélectionnez la configuration que vous voulez

---

## 📝 Shortcuts VS Code pratiques

| Raccourci | Action |
|-----------|--------|
| **Ctrl+Shift+P** | Palette de commandes |
| **Ctrl+`** | Ouvrir/fermer terminal |
| **F5** | Démarrer debugging |
| **Shift+F5** | Arrêter debugging |
| **F9** | Toggle breakpoint |
| **Ctrl+Shift+D** | Ouvrir panel debugging |
| **Ctrl+J** | Basculer panel terminal |
| **Ctrl+/** | Commenter/décommenter |
| **Alt+Shift+F** | Formater le code |
| **Ctrl+Shift+X** | Ouvrir extensions |

---

## 🚀 Tâches VS Code

### Créer `.vscode/tasks.json`

```json
{
    "version": "2.0.0",
    "tasks": [
        {
            "label": "Démarrer Serveur",
            "type": "shell",
            "command": "./run_server.sh",
            "problemMatcher": [],
            "group": {
                "kind": "build",
                "isDefault": true
            }
        },
        {
            "label": "Démarrer Client",
            "type": "shell",
            "command": "./run_client.sh",
            "problemMatcher": []
        },
        {
            "label": "Exécuter Tests",
            "type": "shell",
            "command": "./run_tests.sh",
            "problemMatcher": [],
            "group": {
                "kind": "test",
                "isDefault": true
            }
        },
        {
            "label": "Vérification Santé",
            "type": "shell",
            "command": "python3 health_check.py",
            "problemMatcher": []
        },
        {
            "label": "Init Données Demo",
            "type": "shell",
            "command": "python3 init_demo.py",
            "problemMatcher": []
        }
    ]
}
```

### Exécuter les tâches:

- **Ctrl+Shift+B** - Tâche par défaut (Serveur)
- **Ctrl+Shift+T** - Exécuter tests
- **Ctrl+Shift+P** → "Tasks: Run Task" - Sélectionner tâche

---

## 🔍 Exploration du code dans VS Code

### Navigation

- **Ctrl+P** - Ouvrir un fichier rapidement
- **Ctrl+Shift+O** - Goto symbol (fonctions, classes)
- **F12** - Aller à la définition
- **Ctrl+Shift+F** - Rechercher dans les fichiers
- **Ctrl+H** - Remplacer dans les fichiers

### IntelliSense

- **Ctrl+Space** - Auto-complétion
- **Hover** - Voir la documentation
- **Ctrl+K Ctrl+I** - Voir les infos du paramètre

---

## 🧪 Tester dans VS Code

### Option 1: Explorer les tests

1. Cliquez sur l'icône **Test Explorer** (gauche)
2. Cliquez sur **▶️** pour exécuter les tests
3. Cliquez sur un test pour le déboguer

### Option 2: Terminal intégré

```bash
# Terminal: Ctrl+`
python3 -m unittest discover -s tests -v
```

---

## 📚 Ressources utiles

- [VS Code Python Guide](https://code.visualstudio.com/docs/languages/python)
- [Python Extension Docs](https://github.com/Microsoft/vscode-python)
- [Debugging Guide](https://code.visualstudio.com/docs/editor/debugging)

---

## ✨ Structure idéale dans VS Code

Après configuration, votre VS Code devrait ressembler à:

```
BANK_SYSTEM
├── 📂 server/
├── 📂 client/
├── 📂 common/
├── 📂 tests/
├── 📂 database/
├── 📂 .vscode/           (créé)
│   ├── settings.json
│   ├── launch.json
│   └── tasks.json
├── 📄 config.ini
├── 📄 requirements.txt
├── 📄 README.md
└── ... autres fichiers
```

---

## 🎯 Workflow recommandé dans VS Code

1. **Ouvrir le dossier:** File → Open Folder
2. **Installer extensions:** Ctrl+Shift+X
3. **Créer env virtuel:** Terminal → Ctrl+` → `python3 -m venv venv`
4. **Activer env:** `source venv/bin/activate`
5. **Installer deps:** `pip install -r requirements.txt`
6. **Copier les fichiers config VS Code** (.vscode/)
7. **Recharger VS Code:** Ctrl+Shift+P → "Reload Window"
8. **Commencer le développement!**

---

## ⚡ Quick Start (30 secondes)

```bash
# 1. Copier le projet
cp -r /home/mkf-pop/Bureau/bank_system ~/bank_system

# 2. Ouvrir dans VS Code
code ~/bank_system

# 3. Dans VS Code - Terminal (Ctrl+`)
python3 -m venv venv
source venv/bin/activate    # ou: venv\Scripts\activate (Windows)
pip install -r requirements.txt

# 4. Exécuter les tests (Ctrl+Shift+T ou via l'Explorer)
python3 -m unittest discover -s tests -v

# ✅ C'est prêt!
```

---

## 🆘 Problèmes courants

### Python pas trouvé
**Solution:** 
- Vérifiez que Python est dans le PATH
- Utilisez le sélecteur d'interpréteur: Ctrl+Shift+P → "Select Interpreter"

### Tests ne trouvent pas les modules
**Solution:**
- Activez le venv: `source venv/bin/activate`
- Redémarrez VS Code

### Format du code
**Solution:**
- Installez `black`: `pip install black`
- Configurez dans settings.json (voir ci-dessus)

---

**Prêt à coder! 🚀**

*Créé le: 16 mai 2026*
