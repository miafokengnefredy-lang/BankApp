# 🏦 Système Bancaire Multi-utilisateurs

Système de gestion bancaire sécurisé avec communication en réseau local. Permet à plusieurs utilisateurs de transférer de l'argent, consulter leur solde et communiquer en temps réel.

## 📋 Table des matières

- [Installation](#installation)
- [Démarrage rapide](#démarrage-rapide)
- [Architecture](#architecture)
- [Fonctionnalités](#fonctionnalités)
- [Guide d'utilisation](#guide-dutilisation)
- [Configuration](#configuration)
- [Tests](#tests)
- [Dépannage](#dépannage)
- [Structure du projet](#structure-du-projet)

---

## 📦 Installation

### Prérequis

- **Python 3.8+** (testé sur Python 3.12)
- **pip** (gestionnaire de paquets Python)
- **Réseau local** pour les communications client-serveur

### Étapes d'installation

1. **Clonez ou téléchargez le projet:**
```bash
cd bank_system
```

2. **Installez les dépendances:**
```bash
pip install -r requirements.txt
```

3. **Créez le dossier de base de données:**
```bash
mkdir database
```

---

## 🚀 Démarrage rapide

### Sur Linux/Mac:

**Terminal 1 - Serveur:**
```bash
./run_server.sh
```

**Terminal 2+ - Clients:**
```bash
./run_client.sh
```

### Sur Windows:

**Invite de commandes 1 - Serveur:**
```cmd
run_server.bat
```

**Invite de commandes 2+ - Clients:**
```cmd
run_client.bat
```

### Démarrage manuel (toutes plateformes):

**Serveur:**
```bash
python server/main_server.py
```

**Client:**
```bash
python client/main_client.py
```

---

## 🏗️ Architecture

```
bank_system/
├── server/                    # Logique serveur central
│   ├── main_server.py        # Serveur TCP principal
│   ├── database.py           # Gestion SQLite
│   ├── user_manager.py       # Gestion des utilisateurs
│   └── transaction_manager.py # Gestion des transactions
├── client/                    # Application cliente
│   ├── main_client.py        # Point d'entrée client
│   ├── gui.py                # Interface graphique (Tkinter)
│   └── network_client.py     # Communication réseau
├── common/                    # Code partagé
│   ├── protocols.py          # Protocoles de communication
│   ├── encryption.py         # Sécurité et cryptage
│   ├── models.py             # Modèles de données
│   └── config_manager.py     # Gestion de configuration
├── database/                  # Données persistantes
│   └── bank.db               # Base de données SQLite
├── tests/                     # Tests unitaires
│   └── test_bank_system.py  # Suite de tests
├── config.ini                # Configuration centralisée
├── requirements.txt          # Dépendances Python
└── README.md                 # Cette documentation
```

---

## ✨ Fonctionnalités

### Phase 1 - Base (✅ Implémentée)

- ✅ **Authentification sécurisée**: Hachage PBKDF2+SHA256 avec salt
- ✅ **Enregistrement des utilisateurs**: Validation des mots de passe
- ✅ **Gestion des comptes**: Consultation et historique des transactions
- ✅ **Transferts d'argent**: Transactions atomiques avec verrouillage

### Phase 2 - Réseau local (✅ Implémentée)

- ✅ **Découverte automatique**: Broadcast UDP pour trouver le serveur
- ✅ **Messagerie instantanée**: Communication directe entre clients
- ✅ **Notifications en temps réel**: Alertes de transferts
- ✅ **Multithreading sécurisé**: Gestion de 50+ connexions simultanées

### Phase 3 - Sécurité (✅ Implémentée)

- ✅ **Sessions sécurisées**: Tokens de session uniques
- ✅ **Logs d'audit**: Historique complet de toutes les actions
- ✅ **Transactions atomiques**: Verrouillage pendant les transferts
- ✅ **Validation des données**: Vérification stricte des entrées

---

## 👥 Guide d'utilisation

### Pour le serveur

Le serveur démarre automatiquement avec:
- Écoute sur `0.0.0.0:5555` (TCP)
- Broadcast de découverte sur port `5557` (UDP)
- Gestion de jusqu'à 50 connexions simultanées
- Base de données SQLite persistante

**Ne nécessite aucune action de l'utilisateur.**

### Pour les clients

#### 1. Lancement
Exécutez `run_client.sh` (Linux/Mac) ou `run_client.bat` (Windows)

#### 2. Inscription
- Cliquez sur "Inscription"
- Entrez un nom d'utilisateur (minimum 3 caractères)
- Entrez un mot de passe (minimum 8 caractères)
- Confirmez le mot de passe
- Cliquez "S'inscrire"

#### 3. Connexion
- Entrez votre nom d'utilisateur et mot de passe
- Cliquez "Découvrir serveur" ou entrez manuellement l'IP du serveur
- Cliquez "Connexion"

#### 4. Opérations disponibles

**Onglet Compte:**
- Voir votre solde en temps réel
- Consulter votre historique de transactions
- Effectuer des transferts vers d'autres utilisateurs

**Onglet Transactions:**
- Historique complet de toutes vos transactions

**Onglet Chat:**
- Voir la liste des utilisateurs connectés
- Envoyer des messages directs

---

## ⚙️ Configuration

### Fichier `config.ini`

```ini
[Server]
host = 0.0.0.0              # Adresse d'écoute
port = 5555                 # Port TCP principal
max_connections = 50        # Max connexions simultanées

[Database]
path = database/bank.db     # Chemin de la BD
backup_interval = 3600      # Intervalle sauvegarde (secondes)

[Security]
encryption_enabled = true   # Activer le cryptage
session_timeout = 1800      # Timeout session (30 min)
min_password_length = 8     # Longueur min mot de passe

[Network]
broadcast_port = 5557       # Port UDP découverte
peer_port_range = 5556-5560 # Plage ports P2P
discovery_interval = 30     # Intervalle découverte (sec)
```

### Modification de la configuration

1. Éditez `config.ini` avec votre éditeur préféré
2. **Redémarrez le serveur** pour que les changements prennent effet
3. Les clients ne nécessitent pas de redémarrage

---

## 🧪 Tests

### Exécuter tous les tests

**Linux/Mac:**
```bash
./run_tests.sh
```

**Windows:**
```cmd
run_tests.bat
```

**Manuel:**
```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

### Tests inclus

- ✅ Hachage et vérification de mots de passe
- ✅ Création et récupération d'utilisateurs
- ✅ Authentification
- ✅ Transferts d'argent
- ✅ Validation des transferts
- ✅ Gestion du solde

**Résultat attendu:** Tous les tests passent ✅

---

## 🔧 Dépannage

### Le serveur ne démarre pas

**Erreur:** `Address already in use`
```bash
# Trouver le processus utilisant le port 5555
lsof -i :5555

# Arrêter le processus
kill -9 <PID>
```

### Le client ne peut pas se connecter au serveur

1. **Vérifiez que le serveur est lancé:**
   - Le serveur doit afficher: `Serveur bancaire démarré sur 0.0.0.0:5555`

2. **Vérifiez l'adresse IP du serveur:**
   - Linux/Mac: `ifconfig` ou `ip addr`
   - Windows: `ipconfig`

3. **Vérifiez le pare-feu:**
   - Assurez-vous que le port 5555 est ouvert

### Erreur: "Impossible de se connecter au serveur"

- Vérifiez que le serveur est démarré
- Vérifiez l'adresse IP (pas 192.168.1. par défaut)
- Utilisez "Découvrir serveur" (plus fiable)

### Les mots de passe ne fonctionnent pas

Les mots de passe doivent faire minimum 8 caractères et sont sensibles à la casse.

### Performance lente

- Si beaucoup de clients sont connectés, le serveur peut être ralenti
- Limiter le nombre de clients simultanés dans `config.ini`
- Redémarrer le serveur régulièrement

---

## 📊 Structure de la base de données

### Table: `users`
```sql
id              INTEGER PRIMARY KEY
username        TEXT UNIQUE NOT NULL
password_hash   BLOB NOT NULL
salt            BLOB NOT NULL
balance         REAL DEFAULT 0.0
created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
is_active       BOOLEAN DEFAULT 1
```

### Table: `transactions`
```sql
id              INTEGER PRIMARY KEY
from_user_id    INTEGER
to_user_id      INTEGER
amount          REAL
type            TEXT (TRANSFER, DEPOSIT, WITHDRAWAL)
timestamp       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
status          TEXT (completed, pending, failed)
```

### Table: `sessions`
```sql
session_id      TEXT PRIMARY KEY
user_id         INTEGER
ip_address      TEXT
connected_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
last_activity   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
```

### Table: `audit_logs`
```sql
id              INTEGER PRIMARY KEY
user_id         INTEGER
action          TEXT (LOGIN, LOGOUT, REGISTER, TRANSFER_SENT, TRANSFER_RECEIVED)
details         TEXT
timestamp       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
```

---

## 🔒 Sécurité

### Points forts

- **Hachage des mots de passe**: PBKDF2 avec 100 000 itérations
- **Salt unique**: 32 bytes par utilisateur
- **Sessions sécurisées**: Tokens aléatoires URL-safe
- **Verrouillage des transactions**: Évite les conditions de course
- **Logs d'audit**: Traçabilité complète
- **Validation des entrées**: Protection contre les injections

### Recommandations

- Utilisez des mots de passe forts (>12 caractères)
- Changez régulièrement vos mots de passe
- Ne partagez pas votre identifiant de session
- Assurez-vous que le serveur est sur un réseau sécurisé

---

## 📝 Protocole de communication

### Format des messages

Tous les messages sont au format JSON:

```json
{
  "type": "auth_request",
  "session_token": "optional",
  "data": {
    "username": "alice",
    "password": "secure_password"
  }
}
```

### Types de messages disponibles

| Type | Direction | Description |
|------|-----------|-------------|
| `auth_request` | Client → Serveur | Authentification |
| `auth_response` | Serveur → Client | Réponse authentification |
| `register_request` | Client → Serveur | Enregistrement |
| `register_response` | Serveur → Client | Réponse enregistrement |
| `transfer` | Client → Serveur | Transfert d'argent |
| `balance_query` | Client → Serveur | Demander le solde |
| `transaction_history` | Client → Serveur | Historique des transactions |
| `direct_msg` | Client → Serveur → Client | Message privé |

---

## 📞 Support et contribution

Pour les questions ou bugs, consultez la documentation ou contactez votre administrateur.

---

**Version:** 1.0.0  
**Dernière mise à jour:** 16 mai 2026  
**Licence:** MIT
