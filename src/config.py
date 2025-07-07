"""
Azure AI Content Lake Platform Configuration
Handles configuration management for the entire platform
"""

import os
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient


@dataclass
class AzureConfig:
    """Azure-specific configuration"""
    subscription_id: str
    resource_group: str
    location: str
    tenant_id: str


@dataclass
class StorageConfig:
    """Storage configuration"""
    account_name: str
    account_key: str
    container_name: str
    data_lake_endpoint: str
    filesystem_name: str


@dataclass
class CognitiveServicesConfig:
    """Cognitive Services configuration"""
    endpoints: Dict[str, str]
    keys: Dict[str, str]


@dataclass
class MLConfig:
    """Machine Learning configuration"""
    workspace_name: str
    compute_target: str
    model_registry: str


@dataclass
class EventHubConfig:
    """Event Hub configuration"""
    namespace: str
    connection_string: str
    hub_name: str


@dataclass
class MonitoringConfig:
    """Monitoring configuration"""
    instrumentation_key: str
    log_analytics_workspace_id: str


class ConfigManager:
    """Centralized configuration manager"""
    
    def __init__(self, environment: str = "dev"):
        self.environment = environment
        self.credential = DefaultAzureCredential()
        self._config_cache = {}
        
        # Load base configuration
        self._load_base_config()
        
        # Initialize Key Vault client
        key_vault_url = os.getenv("KEY_VAULT_URL")
        if key_vault_url:
            self.secret_client = SecretClient(
                vault_url=key_vault_url,
                credential=self.credential
            )
    
    def _load_base_config(self):
        """Load base configuration from environment variables"""
        self.azure_config = AzureConfig(
            subscription_id=os.getenv("AZURE_SUBSCRIPTION_ID", ""),
            resource_group=os.getenv("AZURE_RESOURCE_GROUP", ""),
            location=os.getenv("AZURE_LOCATION", "East US"),
            tenant_id=os.getenv("AZURE_TENANT_ID", "")
        )
    
    def get_secret(self, secret_name: str) -> str:
        """Retrieve secret from Key Vault"""
        if not hasattr(self, 'secret_client'):
            raise ValueError("Key Vault client not initialized")
        
        if secret_name in self._config_cache:
            return self._config_cache[secret_name]
        
        try:
            secret = self.secret_client.get_secret(secret_name)
            self._config_cache[secret_name] = secret.value
            return secret.value
        except Exception as e:
            raise ValueError(f"Failed to retrieve secret {secret_name}: {str(e)}")
    
    def get_storage_config(self) -> StorageConfig:
        """Get storage configuration"""
        return StorageConfig(
            account_name=os.getenv("STORAGE_ACCOUNT_NAME", ""),
            account_key=self.get_secret("storage-account-key"),
            container_name=os.getenv("STORAGE_CONTAINER", "data"),
            data_lake_endpoint=os.getenv("DATA_LAKE_ENDPOINT", ""),
            filesystem_name=os.getenv("DATA_LAKE_FILESYSTEM", "datalake")
        )
    
    def get_cognitive_services_config(self) -> CognitiveServicesConfig:
        """Get cognitive services configuration"""
        endpoints = {
            "computer_vision": os.getenv("COMPUTER_VISION_ENDPOINT", ""),
            "text_analytics": os.getenv("TEXT_ANALYTICS_ENDPOINT", ""),
            "form_recognizer": os.getenv("FORM_RECOGNIZER_ENDPOINT", ""),
            "speech": os.getenv("SPEECH_ENDPOINT", ""),
            "translator": os.getenv("TRANSLATOR_ENDPOINT", "")
        }
        
        keys = {
            "computer_vision": self.get_secret("cognitive-services-vision-key"),
            "text_analytics": self.get_secret("cognitive-services-text-key"),
            "form_recognizer": self.get_secret("cognitive-services-form-key"),
            "speech": self.get_secret("cognitive-services-speech-key"),
            "translator": self.get_secret("cognitive-services-translator-key")
        }
        
        return CognitiveServicesConfig(endpoints=endpoints, keys=keys)
    
    def get_ml_config(self) -> MLConfig:
        """Get machine learning configuration"""
        return MLConfig(
            workspace_name=os.getenv("ML_WORKSPACE_NAME", ""),
            compute_target=os.getenv("ML_COMPUTE_TARGET", "cpu-cluster"),
            model_registry=os.getenv("ML_MODEL_REGISTRY", "models")
        )
    
    def get_event_hub_config(self) -> EventHubConfig:
        """Get Event Hub configuration"""
        return EventHubConfig(
            namespace=os.getenv("EVENT_HUB_NAMESPACE", ""),
            connection_string=self.get_secret("event-hub-connection-string"),
            hub_name=os.getenv("EVENT_HUB_NAME", "content-events")
        )
    
    def get_monitoring_config(self) -> MonitoringConfig:
        """Get monitoring configuration"""
        return MonitoringConfig(
            instrumentation_key=self.get_secret("application-insights-key"),
            log_analytics_workspace_id=os.getenv("LOG_ANALYTICS_WORKSPACE_ID", "")
        )
    
    def get_all_config(self) -> Dict[str, Any]:
        """Get all configuration as a dictionary"""
        return {
            "azure": self.azure_config,
            "storage": self.get_storage_config(),
            "cognitive_services": self.get_cognitive_services_config(),
            "ml": self.get_ml_config(),
            "event_hub": self.get_event_hub_config(),
            "monitoring": self.get_monitoring_config()
        }


# Global configuration instance
config_manager = ConfigManager()


def get_config() -> ConfigManager:
    """Get the global configuration manager instance"""
    return config_manager
