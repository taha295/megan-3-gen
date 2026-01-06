"""
MEGAN Configuration Management
Handles all system configuration with security and compliance
"""

import os
from typing import Optional, List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings
from pathlib import Path


class MEGANConfig(BaseSettings):
    """Main configuration class for MEGAN system"""
    
    # Environment
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    api_version: str = Field(default="v1", env="API_VERSION")
    api_prefix: str = Field(default="/api", env="API_PREFIX")
    
    # Security
    secret_key: str = Field(..., env="SECRET_KEY")
    jwt_secret_key: str = Field(..., env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    encryption_key: str = Field(..., env="ENCRYPTION_KEY")
    
    # Model Configuration
    model_base_path: Path = Field(default=Path("./models"), env="MODEL_BASE_PATH")
    default_model: str = Field(default="megan_v1", env="DEFAULT_MODEL")
    model_device: str = Field(default="cuda", env="MODEL_DEVICE")
    model_precision: str = Field(default="fp16", env="MODEL_PRECISION")
    max_context_length: int = Field(default=4096, env="MAX_CONTEXT_LENGTH")
    batch_size: int = Field(default=8, env="BATCH_SIZE")
    
    # RAG Configuration
    vector_db_type: str = Field(default="faiss", env="VECTOR_DB_TYPE")
    vector_db_path: Path = Field(default=Path("./data/vector_db"), env="VECTOR_DB_PATH")
    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2", 
        env="EMBEDDING_MODEL"
    )
    top_k_retrieval: int = Field(default=5, env="TOP_K_RETRIEVAL")
    
    # Database
    database_url: str = Field(..., env="DATABASE_URL")
    mongodb_url: str = Field(..., env="MONGODB_URL")
    redis_url: str = Field(..., env="REDIS_URL")
    
    # Medical Data Storage
    data_root_path: Path = Field(default=Path("./data"), env="DATA_ROOT_PATH")
    ehr_data_path: Path = Field(default=Path("./data/ehr"), env="EHR_DATA_PATH")
    medical_records_path: Path = Field(
        default=Path("./data/medical_records"), 
        env="MEDICAL_RECORDS_PATH"
    )
    encrypted_storage_path: Path = Field(
        default=Path("./data/encrypted"), 
        env="ENCRYPTED_STORAGE_PATH"
    )
    
    # Compliance
    hipaa_mode: bool = Field(default=True, env="HIPAA_MODE")
    gdpr_mode: bool = Field(default=True, env="GDPR_MODE")
    audit_logging: bool = Field(default=True, env="AUDIT_LOGGING")
    data_retention_days: int = Field(default=2555, env="DATA_RETENTION_DAYS")
    anonymization_enabled: bool = Field(default=True, env="ANONYMIZATION_ENABLED")
    
    # External APIs
    pubmed_api_key: Optional[str] = Field(default=None, env="PUBMED_API_KEY")
    nih_api_key: Optional[str] = Field(default=None, env="NIH_API_KEY")
    who_api_endpoint: str = Field(
        default="https://api.who.int", 
        env="WHO_API_ENDPOINT"
    )
    
    # Monitoring
    mlflow_tracking_uri: str = Field(
        default="http://localhost:5000", 
        env="MLFLOW_TRACKING_URI"
    )
    prometheus_port: int = Field(default=9090, env="PROMETHEUS_PORT")
    sentry_dsn: Optional[str] = Field(default=None, env="SENTRY_DSN")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Training Configuration
    training_data_path: Path = Field(
        default=Path("./data/training"), 
        env="TRAINING_DATA_PATH"
    )
    validation_split: float = Field(default=0.1, env="VALIDATION_SPLIT")
    learning_rate: float = Field(default=2e-4, env="LEARNING_RATE")
    warmup_steps: int = Field(default=100, env="WARMUP_STEPS")
    gradient_accumulation_steps: int = Field(
        default=4, 
        env="GRADIENT_ACCUMULATION_STEPS"
    )
    lora_r: int = Field(default=8, env="LORA_R")
    lora_alpha: int = Field(default=16, env="LORA_ALPHA")
    lora_dropout: float = Field(default=0.05, env="LORA_DROPOUT")
    
    # Performance
    max_workers: int = Field(default=4, env="MAX_WORKERS")
    cache_enabled: bool = Field(default=True, env="CACHE_ENABLED")
    cache_ttl: int = Field(default=3600, env="CACHE_TTL")
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60, env="RATE_LIMIT_PER_MINUTE")
    rate_limit_burst: int = Field(default=10, env="RATE_LIMIT_BURST")
    
    # Deployment
    docker_registry: Optional[str] = Field(default=None, env="DOCKER_REGISTRY")
    k8s_namespace: str = Field(default="megan-production", env="K8S_NAMESPACE")
    replicas: int = Field(default=3, env="REPLICAS")
    
    @field_validator("model_device")
    @classmethod
    def validate_device(cls, v):
        allowed = ["cuda", "cpu", "mps"]
        if v not in allowed:
            raise ValueError(f"Device must be one of {allowed}")
        return v
    
    @field_validator("model_precision")
    @classmethod
    def validate_precision(cls, v):
        allowed = ["fp32", "fp16", "int8"]
        if v not in allowed:
            raise ValueError(f"Precision must be one of {allowed}")
        return v
    
    @field_validator("vector_db_type")
    @classmethod
    def validate_vector_db(cls, v):
        allowed = ["faiss", "milvus", "chromadb"]
        if v not in allowed:
            raise ValueError(f"Vector DB type must be one of {allowed}")
        return v
    
    def create_directories(self):
        """Create necessary directories if they don't exist"""
        directories = [
            self.model_base_path,
            self.vector_db_path,
            self.data_root_path,
            self.ehr_data_path,
            self.medical_records_path,
            self.encrypted_storage_path,
            self.training_data_path,
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False
    }


# Global configuration instance
def get_config() -> MEGANConfig:
    """Get global configuration instance"""
    return MEGANConfig()
