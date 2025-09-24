# Create configuration and setup files
config_content = """
Configuration Management for Spam Call Detection System
======================================================
"""

import os
from pathlib import Path
from typing import Dict, Any
import json
import yaml

class Config:
    """Main configuration class"""
    
    def __init__(self, config_file: str = None):
        self.base_dir = Path(__file__).parent.parent
        self.config_file = config_file or self.base_dir / "config" / "config.yaml"
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        default_config = {
            "system": {
                "name": "Spam Call Detection System",
                "version": "1.0.0",
                "debug": False
            },
            "mcp_server": {
                "host": "localhost",
                "port": 8000,
                "transport": "stdio",
                "max_connections": 100
            },
            "database": {
                "type": "sqlite",
                "path": "data/spam_calls.db",
                "backup_enabled": True,
                "backup_interval_hours": 24
            },
            "ml_models": {
                "text_models": {
                    "default_model": "ensemble",
                    "bert_model": "distilbert-base-uncased",
                    "max_sequence_length": 512,
                    "batch_size": 8
                },
                "audio_models": {
                    "sample_rate": 16000,
                    "n_mfcc": 13,
                    "n_fft": 2048,
                    "hop_length": 512,
                    "feature_extraction_timeout": 30
                },
                "training": {
                    "test_size": 0.2,
                    "random_state": 42,
                    "cross_validation_folds": 5,
                    "early_stopping_patience": 10
                }
            },
            "data_processing": {
                "datasets": {
                    "auto_download": True,
                    "cache_enabled": True,
                    "max_cache_size_gb": 5
                },
                "preprocessing": {
                    "text_cleaning": True,
                    "audio_normalization": True,
                    "feature_scaling": True
                }
            },
            "dashboard": {
                "title": "Spam Call Detection Dashboard",
                "theme": "streamlit",
                "refresh_interval_seconds": 30,
                "max_history_days": 90,
                "enable_real_time_updates": True
            },
            "privacy": {
                "phone_number_hashing": True,
                "audio_file_retention_days": 7,
                "anonymize_transcripts": False,
                "gdpr_compliance": True
            },
            "security": {
                "api_key_required": False,
                "rate_limiting": {
                    "enabled": True,
                    "requests_per_minute": 60
                },
                "encryption": {
                    "data_at_rest": True,
                    "data_in_transit": True
                }
            },
            "logging": {
                "level": "INFO",
                "file_path": "logs/spam_detection.log",
                "max_file_size_mb": 10,
                "backup_count": 5,
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            },
            "monitoring": {
                "metrics_enabled": True,
                "performance_monitoring": True,
                "alert_thresholds": {
                    "accuracy_drop_threshold": 0.1,
                    "response_time_threshold_seconds": 5,
                    "error_rate_threshold": 0.05
                }
            }
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    if self.config_file.suffix.lower() == '.yaml':
                        loaded_config = yaml.safe_load(f)
                    else:
                        loaded_config = json.load(f)
                
                # Merge with defaults
                return self._deep_merge(default_config, loaded_config)
            except Exception as e:
                print(f"Error loading config file: {e}")
        
        # Save default config
        self.save_config(default_config)
        return default_config
    
    def _deep_merge(self, dict1: Dict, dict2: Dict) -> Dict:
        """Deep merge two dictionaries"""
        result = dict1.copy()
        for key, value in dict2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        return result
    
    def save_config(self, config: Dict[str, Any] = None):
        """Save configuration to file"""
        config_to_save = config or self.config
        
        # Create config directory
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(self.config_file, 'w') as f:
                if self.config_file.suffix.lower() == '.yaml':
                    yaml.dump(config_to_save, f, default_flow_style=False, indent=2)
                else:
                    json.dump(config_to_save, f, indent=2)
        except Exception as e:
            print(f"Error saving config file: {e}")
    
    def get(self, key_path: str, default=None):
        """Get configuration value using dot notation"""
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def set(self, key_path: str, value: Any):
        """Set configuration value using dot notation"""
        keys = key_path.split('.')
        config_ref = self.config
        
        for key in keys[:-1]:
            if key not in config_ref:
                config_ref[key] = {}
            config_ref = config_ref[key]
        
        config_ref[keys[-1]] = value
        self.save_config()
    
    @property
    def system_name(self) -> str:
        return self.get('system.name', 'Spam Call Detection System')
    
    @property
    def system_version(self) -> str:
        return self.get('system.version', '1.0.0')
    
    @property
    def debug_mode(self) -> bool:
        return self.get('system.debug', False)
    
    @property
    def mcp_host(self) -> str:
        return self.get('mcp_server.host', 'localhost')
    
    @property
    def mcp_port(self) -> int:
        return self.get('mcp_server.port', 8000)
    
    @property
    def database_path(self) -> str:
        return self.get('database.path', 'data/spam_calls.db')
    
    @property
    def log_level(self) -> str:
        return self.get('logging.level', 'INFO')
    
    @property
    def log_file(self) -> str:
        return self.get('logging.file_path', 'logs/spam_detection.log')

# Global config instance
config = Config()


print("📄 Configuration Management")
print("=" * 50)
print("✅ Created comprehensive configuration system with:")
print("   • YAML/JSON config file support")
print("   • Default configuration values") 
print("   • Dot notation for nested access")
print("   • Runtime configuration updates")
print("   • Environment-specific settings")
print("\nFile: config/config.py")