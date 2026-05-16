# 🏦 Système Bancaire Multi-utilisateurs

Système de gestion bancaire sécurisé avec communication en réseau local.

## 🚀 Démarrage en 2 minutes

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Initialiser les données de démonstration
python init_demo.py

# 3. Démarrer le serveur (Terminal 1)
./run_server.sh          # Linux/Mac
# ou
run_server.bat           # Windows

# 4. Démarrer le client (Terminal 2+)
./run_client.sh          # Linux/Mac
# ou
run_client.bat           # Windows
```

## ✨ Fonctionnalités

- ✅ Authentification sécurisée (PBKDF2+SHA256)
- ✅ Enregistrement des utilisateurs
- ✅ Transferts d'argent avec verrouillage
- ✅ Messagerie instantanée
- ✅ Découverte automatique du serveur
- ✅ Logs d'audit complets
- ✅ 50+ connexions simultanées

## 📦 Structure

```
├── server/          # Logique serveur
├── client/          # Application cliente (GUI)
├── common/          # Code partagé
├── tests/           # Tests unitaires
├── database/        # Base de données
└── config.ini       # Configuration
```

## 📝 Documentation

- **[DEMARRAGE_RAPIDE.md](DEMARRAGE_RAPIDE.md)** - Guide de démarrage
- **[DOCUMENTATION.md](DOCUMENTATION.md)** - Documentation complète

## 🧪 Tests

```bash
./run_tests.sh       # Linux/Mac
# ou
run_tests.bat        # Windows
```

## 🔐 Sécurité

- Hachage PBKDF2 avec 100 000 itérations
- Salt unique de 32 bytes
- Tokens de session sécurisés
- Verrouillage des transactions

## 📊 Configuration

Modifiez `config.ini` pour personnaliser:
- Port du serveur (défaut: 5555)
- Timeout des sessions
- Longueur minimale des mots de passe
- Ports P2P

## 💡 Utilisation

### Serveur
Aucune configuration nécessaire, démarre simplement sur 0.0.0.0:5555

### Client
1. Inscription (username + password min 8 char)
2. Connexion automatique
3. Utilisez l'interface graphique

## 📞 Support

Consultez DOCUMENTATION.md pour plus d'informations.

---

**Version:** 1.0.0 | **Python:** 3.8+ | **Licence:** MIT