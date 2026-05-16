# 🚀 Démarrage Rapide - Système Bancaire

Ce fichier vous guide pour démarrer le système en quelques minutes.

## 1️⃣ Installation (2 minutes)

### Linux/Mac:
```bash
# Installer les dépendances
pip install -r requirements.txt

# Créer le dossier de base de données
mkdir database
```

### Windows:
```cmd
# Installer les dépendances
pip install -r requirements.txt

# Créer le dossier de base de données
mkdir database
```

## 2️⃣ Démarrer le serveur

**Linux/Mac:**
```bash
./run_server.sh
```

**Windows:**
```cmd
run_server.bat
```

Vous devriez voir:
```
Serveur bancaire démarré sur 0.0.0.0:5555
```

## 3️⃣ Démarrer le client

**Ouvrez un NOUVEAU terminal/invite de commandes** et exécutez:

**Linux/Mac:**
```bash
./run_client.sh
```

**Windows:**
```cmd
run_client.bat
```

L'interface graphique devrait s'ouvrir.

## 4️⃣ Utiliser l'application

### Première utilisation:

1. Cliquez sur **"Inscription"**
2. Entrez un nom d'utilisateur (min 3 caractères)
3. Entrez un mot de passe (min 8 caractères)
4. Cliquez **"S'inscrire"**

### Connexion:

1. Entrez votre nom d'utilisateur et mot de passe
2. Cliquez sur **"Découvrir serveur"** (automatique) ou entrez manuellement l'IP
3. Cliquez **"Connexion"**

### Transfert d'argent:

1. Allez dans l'onglet **"Compte"**
2. Entrez le nom de l'utilisateur destinataire
3. Entrez le montant
4. Cliquez **"Transférer"**

## 5️⃣ Tester avec plusieurs clients

Lancez plusieurs instances du client:

```bash
# Terminal 1 - Serveur
./run_server.sh

# Terminal 2 - Client 1
./run_client.sh

# Terminal 3 - Client 2
./run_client.sh

# Terminal 4 - Client 3 (optionnel)
./run_client.sh
```

Testez les transferts entre les clients!

## ⚡ Commandes utiles

### Exécuter les tests:
```bash
# Linux/Mac
./run_tests.sh

# Windows
run_tests.bat
```

### Voir l'historique des transactions:
1. Allez dans l'onglet **"Historique"**
2. Cliquez **"Actualiser l'historique"**

### Voir les utilisateurs connectés:
1. Allez dans l'onglet **"Chat"**
2. La liste s'affiche automatiquement

## 🆘 Problèmes courants

### Le serveur n'écoute pas

```bash
# Utilisez le port 5555 par défaut
# Si erreur "Address already in use", arrêtez le processus existant:
# Linux/Mac:
lsof -i :5555 | awk 'NR==2 {print $2}' | xargs kill

# Windows (PowerShell):
netstat -ano | findstr :5555
```

### Le client ne trouve pas le serveur

1. Cliquez **"Découvrir serveur"** dans l'interface
2. Si ça ne fonctionne pas, entrez l'IP manuellement:
   - Linux/Mac: `ifconfig | grep inet` ou `hostname -I`
   - Windows: `ipconfig`

### Les identifiants ne marchent pas

- Les mots de passe font minimum 8 caractères
- Vérifiez votre nom d'utilisateur et mot de passe
- Vous devez vous inscrire avant de vous connecter

---

✅ **C'est tout!** Vous êtes prêt à tester le système bancaire.

Pour plus d'informations, consultez **DOCUMENTATION.md**
