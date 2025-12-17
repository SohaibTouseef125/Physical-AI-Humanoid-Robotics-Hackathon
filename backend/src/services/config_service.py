import os
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class ConfigService:
    def __init__(self):
        self.required_vars = [
            "GEMINI_API_KEY",
            "NEON_DATABASE_URL",
            "QDRANT_API_KEY",
            "QDRANT_CLUSTER_ENDPOINT",
            "QDRANT_CLUSTER_ID",
            "QDRANT_COLLECTION_NAME"
        ]
        self.config = {}
        self._load_and_validate()

    def _load_and_validate(self):
        """Load environment variables and validate required ones."""
        missing_vars = []

        for var in self.required_vars:
            value = os.getenv(var)
            if not value:
                missing_vars.append(var)
            else:
                self.config[var] = value

        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

        logger.info("All required environment variables are present and valid")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        return self.config.get(key, default)

    def get_all(self) -> Dict[str, Any]:
        """Get all configuration values."""
        return self.config.copy()

# Global config service instance
config_service = ConfigService()