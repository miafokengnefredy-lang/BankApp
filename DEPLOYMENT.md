# 📋 Guide de Déploiement - Système Bancaire

## Vue d'ensemble

Ce guide explique comment déployer le système bancaire dans un environnement de production.

## 🔧 Étapes de déploiement

### 1. Préparation du serveur

#### Sur le serveur principal:

```bash
# 1. Clonez le projet
git clone <repository-url> /opt/bank-system
cd /opt/bank-system

# 2. Installez Python 3.8+
sudo apt-get update
sudo apt-get install python3.8 python3.8-venv python3.8-dev

# 3. Créez un environnement virtuel
python3.8 -m venv venv
source venv/bin/activate

# 4. Installez les dépendances
pip install -r requirements.txt

# 5. Créez un utilisateur de service (Linux)
sudo useradd -m -s /bin/bash bankservice
sudo chown -R bankservice:bankservice /opt/bank-system

# 6. Testez l'installation
python3 health_check.py
```

### 2. Configuration pour la production

#### Modifiez `config.ini`:

```ini
[Server]
host = 0.0.0.0              # Écouter sur tous les interfaces
port = 5555                 # Port accessible sur le réseau
max_connections = 100       # Augmentez pour plus de clients

[Database]
path = /var/lib/bank/db/bank.db    # Chemin persistant
backup_interval = 1800      # Sauvegarde chaque 30 min

[Security]
encryption_enabled = true   # TOUJOURS activé
session_timeout = 900       # 15 minutes
min_password_length = 12    # Plus strict en production

[Network]
broadcast_port = 5557
peer_port_range = 5556-5560
discovery_interval = 30
```

### 3. Sauvegarde et sécurité

#### Créer une sauvegarde automatique:

```bash
# Script de sauvegarde quotidienne
sudo crontab -e

# Ajouter:
0 2 * * * /opt/bank-system/backup.sh >> /var/log/bank-backup.log 2>&1
```

#### Créer `/opt/bank-system/backup.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/bank-system"
DB_PATH="/var/lib/bank/db/bank.db"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
cp $DB_PATH $BACKUP_DIR/bank_$DATE.db.backup

# Garder seulement les 30 dernières sauvegardes
find $BACKUP_DIR -name "*.backup" -mtime +30 -delete

echo "Sauvegarde complétée: $DATE"
```

### 4. Démarrage automatique (Systemd - Linux)

#### Créer `/etc/systemd/system/bank-server.service`:

```ini
[Unit]
Description=Système Bancaire - Serveur
After=network.target

[Service]
Type=simple
User=bankservice
WorkingDirectory=/opt/bank-system
Environment="PATH=/opt/bank-system/venv/bin"
ExecStart=/opt/bank-system/venv/bin/python server/main_server.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

#### Activer le service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable bank-server
sudo systemctl start bank-server

# Vérifier le statut
sudo systemctl status bank-server

# Voir les logs
sudo journalctl -u bank-server -f
```

### 5. Configuration du pare-feu

#### UFW (Ubuntu):

```bash
# Ouvrir le port du serveur
sudo ufw allow 5555/tcp

# Ouvrir le port de découverte
sudo ufw allow 5557/udp

# Vérifier
sudo ufw status
```

#### IPTables (Redhat):

```bash
sudo firewall-cmd --permanent --add-port=5555/tcp
sudo firewall-cmd --permanent --add-port=5557/udp
sudo firewall-cmd --reload
```

### 6. Monitoring et logs

#### Configuration des logs:

```bash
# Créer le dossier des logs
sudo mkdir -p /var/log/bank-system
sudo chown bankservice:bankservice /var/log/bank-system

# Configurer la rotation des logs
sudo tee /etc/logrotate.d/bank-system << EOF
/var/log/bank-system/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 bankservice bankservice
    sharedscripts
}
EOF
```

#### Ajouter le monitoring:

```bash
# Vérifier le statut du serveur
*/5 * * * * /opt/bank-system/monitor.sh
```

#### Créer `monitor.sh`:

```bash
#!/bin/bash
PORT=5555
RETRIES=3
TIMEOUT=5

# Tenter 3 connexions
for i in {1..$RETRIES}; do
    timeout $TIMEOUT bash -c "echo '' > /dev/tcp/localhost/$PORT" 2>/dev/null
    if [ $? -eq 0 ]; then
        exit 0  # Serveur actif
    fi
done

# Si aucune connexion réussie, redémarrer
sudo systemctl restart bank-server
echo "$(date): Serveur redémarré" >> /var/log/bank-monitor.log
```

### 7. Performance et optimisation

#### Augmentez les descripteurs de fichiers:

```bash
# /etc/security/limits.conf
bankservice soft nofile 65536
bankservice hard nofile 65536
```

#### Optimisez le kernel (pour plus de connexions):

```bash
# /etc/sysctl.conf
net.core.somaxconn = 4096
net.ipv4.tcp_max_syn_backlog = 4096
```

### 8. Test de déploiement

```bash
# Sur la machine serveur
curl -X GET http://localhost:5555

# Depuis un client (remplacez 192.168.1.X par l'IP réelle)
python3 client/main_client.py --server-ip 192.168.1.X
```

### 9. Dépannage en production

#### Le serveur ne démarre pas:

```bash
# Vérifier les logs
sudo journalctl -u bank-server -n 100

# Vérifier les permissions
ls -la /var/lib/bank/db/

# Vérifier les ports
sudo netstat -tlnp | grep 5555
```

#### Performance lente:

```bash
# Vérifier la charge serveur
top

# Vérifier l'usage disque
df -h

# Vérifier la base de données
du -sh /var/lib/bank/db/bank.db
```

#### Problèmes de connexion réseau:

```bash
# Tester la connectivité
ping <server-ip>
nc -zv <server-ip> 5555  # Test port TCP
nc -zu <server-ip> 5557  # Test port UDP
```

## 📊 Configuration haute disponibilité (Optionnel)

Pour un déploiement critique, envisagez:

1. **Réplication de base de données**: Utilisez SQLite avec réplication
2. **Équilibrage de charge**: Utilisez HAProxy pour plusieurs serveurs
3. **Sauvegarde géographique**: Synchronisez les sauvegardes vers une autre région
4. **Monitoring**: Utilisez Prometheus + Grafana

## 🔐 Sécurité en production

### Points critiques:

- ✅ Utilisez HTTPS/TLS pour les connexions clientes
- ✅ Authentifiez les clients via certificats
- ✅ Activez les pare-feu
- ✅ Limitez les connexions par IP
- ✅ Archivez les logs d'audit
- ✅ Chiffrez les sauvegardes

### Exemple avec TLS:

```python
# Dans main_server.py
import ssl
context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain("cert.pem", "key.pem")
# Utilisez context lors de l'écoute
```

## 📞 Support et escalade

En cas de problème:

1. Vérifiez les logs: `sudo journalctl -u bank-server`
2. Exécutez `health_check.py`
3. Vérifiez la connectivité réseau
4. Contactez votre administrateur système

---

**Version:** 1.0.0 | **Date:** 16 mai 2026
