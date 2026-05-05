"""
Configuration Manager for Agentic System
Handles loading and managing agent configurations
"""
import yaml
import os
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()


class ConfigManager:
    """Manages system and agent configurations"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = config_dir
        self.configs = {}
        self.env_vars = {}
        
        self._load_env_vars()
        print("✅ Config Manager initialized")
    
    def _load_env_vars(self):
        """Load environment variables"""
        self.env_vars = {
            "GROQ_API_KEY": os.getenv("GROQ_API_KEY"),
            "GEMINI_API_KEY": os.getenv("GEMINI_SARHAD"),
            "GOOGLE_CLOUD_VISION_KEY_PATH": os.getenv("GOOGLE_CLOUD_VISION_KEY_PATH"),
            "MATHPIX_APP_ID": os.getenv("MATHPIX_APP_ID"),
            "MATHPIX_APP_KEY": os.getenv("MATHPIX_APP_KEY")
        }
    
    def load_config(self, config_name: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        config_path = os.path.join(self.config_dir, f"{config_name}.yaml")
        
        if not os.path.exists(config_path):
            print(f"⚠️ Config file not found: {config_path}, using defaults")
            return self._get_default_config(config_name)
        
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            
            self.configs[config_name] = config
            print(f"✅ Loaded config: {config_name}")
            return config
        
        except Exception as e:
            print(f"❌ Error loading config {config_name}: {e}")
            return self._get_default_config(config_name)
    
    def _get_default_config(self, config_name: str) -> Dict[str, Any]:
        """Return default configuration"""
        defaults = {
            "agents": {
                "orchestrator": {
                    "max_retries": 3,
                    "timeout": 300,
                    "priority": 10
                },
                "image_analysis": {
                    "enable_diagram_detection": True,
                    "preprocessing_mode": "adaptive",
                    "quality_threshold": 0.7
                },
                "ocr": {
                    "prefer_local": False,
                    "fallback_enabled": True,
                    "confidence_threshold": 0.5,
                    "engines": ["api", "florence", "got", "easyocr"]
                },
                "qa": {
                    "enable_validation": True,
                    "min_text_length": 20,
                    "check_hallucination": True
                },
                "document": {
                    "format": "docx",
                    "embed_diagrams": True,
                    "add_metadata": True
                },
                "privacy": {
                    "enable_pii_detection": True,
                    "enable_consent_check": True,
                    "data_retention_days": 30
                }
            },
            "ethics": {
                "enable_bias_detection": True,
                "enable_transparency_logging": True,
                "require_user_consent": True,
                "anonymize_data": False
            },
            "system": {
                "max_concurrent_agents": 6,
                "message_queue_size": 1000,
                "log_level": "INFO",
                "enable_metrics": True
            }
        }
        
        return defaults.get(config_name, {})
    
    def get_agent_config(self, agent_type: str) -> Dict[str, Any]:
        """Get configuration for specific agent"""
        if "agents" not in self.configs:
            self.load_config("agents")
        
        agents_config = self.configs.get("agents", {})
        return agents_config.get(agent_type, {})
    
    def get_env_var(self, key: str, default: str = None) -> str:
        """Get environment variable"""
        return self.env_vars.get(key, default)
    
    def has_api_key(self, service: str) -> bool:
        """Check if API key exists for service"""
        key_map = {
            "groq": "GROQ_API_KEY",
            "gemini": "GEMINI_API_KEY",
            "google_vision": "GOOGLE_CLOUD_VISION_KEY_PATH",
            "mathpix": "MATHPIX_APP_ID"
        }
        
        key_name = key_map.get(service.lower())
        if not key_name:
            return False
        
        return bool(self.env_vars.get(key_name))
    
    def get_system_config(self) -> Dict[str, Any]:
        """Get system-wide configuration"""
        if "system" not in self.configs:
            self.load_config("agents")
        
        return self.configs.get("agents", {}).get("system", {})
    
    def get_ethics_config(self) -> Dict[str, Any]:
        """Get ethics configuration"""
        if "ethics" not in self.configs:
            self.load_config("agents")
        
        return self.configs.get("agents", {}).get("ethics", {})
