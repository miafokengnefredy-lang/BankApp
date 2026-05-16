"""
Gestionnaire de configuration centralisé
Lit depuis config.ini et fournit les paramètres à l'application
"""
import configparser
from pathlib import Path
from typing import Any, Optional

class ConfigManager:
    _instance = None
    _config = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._load_config()
        return cls._instance
    
    def _load_config(self):
        """Charge la configuration depuis config.ini"""
        self._config = configparser.ConfigParser()
        config_path = Path(__file__).parent.parent / 'config.ini'
        
        if not config_path.exists():
            raise FileNotFoundError(f"Fichier config.ini manquant à: {config_path}")
        
        self._config.read(config_path)
    
    def get(self, section: str, key: str, fallback: Any = None) -> Any:
        """Récupère une valeur de configuration"""
        try:
            return self._config.get(section, key)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return fallback
    
    def get_int(self, section: str, key: str, fallback: int = None) -> int:
        """Récupère une valeur entière"""
        try:
            return self._config.getint(section, key)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return fallback
    
    def get_bool(self, section: str, key: str, fallback: bool = None) -> bool:
        """Récupère une valeur booléenne"""
        try:
            return self._config.getboolean(section, key)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return fallback
    
    # Propriétés pratiques pour le serveur
    @property
    def server_host(self) -> str:
        return self.get('Server', 'host', '0.0.0.0')
    
    @property
    def server_port(self) -> int:
        return self.get_int('Server', 'port', 5555)
    
    @property
    def max_connections(self) -> int:
        return self.get_int('Server', 'max_connections', 50)
    
    @property
    def database_path(self) -> str:
        return self.get('Database', 'path', 'database/bank.db')
    
    @property
    def backup_interval(self) -> int:
        return self.get_int('Database', 'backup_interval', 3600)
    
    @property
    def encryption_enabled(self) -> bool:
        return self.get_bool('Security', 'encryption_enabled', True)
    
    @property
    def session_timeout(self) -> int:
        return self.get_int('Security', 'session_timeout', 1800)
    
    @property
    def min_password_length(self) -> int:
        return self.get_int('Security', 'min_password_length', 8)
    
    @property
    def broadcast_port(self) -> int:
        return self.get_int('Network', 'broadcast_port', 5557)
    
    @property
    def peer_port_start(self) -> int:
        port_range = self.get('Network', 'peer_port_range', '5556-5560')
        return int(port_range.split('-')[0])
    
    @property
    def peer_port_end(self) -> int:
        port_range = self.get('Network', 'peer_port_range', '5556-5560')
        return int(port_range.split('-')[1])
    
    @property
    def discovery_interval(self) -> int:
        return self.get_int('Network', 'discovery_interval', 30)
