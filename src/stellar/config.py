"""Configuration management for STELLAR system"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # Core Configuration
    env: str = "development"
    debug: bool = True
    log_level: str = "INFO"
    
    # Google Cloud & Gemini
    gcp_project_id: Optional[str] = None
    google_api_key: Optional[str] = None
    gemini_model: str = "gemini-1.5-flash"
    gemini_max_tokens: int = 4096
    gemini_temperature: float = 0.3
    
    # AIKosh Integration
    aikosh_param_endpoint: Optional[str] = None
    aikosh_chitrarth_endpoint: Optional[str] = None
    aikosh_api_key: Optional[str] = None
    
    # Database Configuration
    database_url: str = "postgresql://stellar_user:stellar_password@localhost:5432/stellar_healthcare"
    db_pool_size: int = 10
    db_max_overflow: int = 20
    
    # RAG Configuration
    faiss_index_path: str = "./data/faiss_indices/compliance_policies.faiss"
    policy_embed_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Compliance Configuration
    audit_log_retention_days: int = 2555  # 7 years
    pii_redaction_enabled: bool = True
    immutable_audit_logging: bool = True
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4
    
    # Deployment
    deployment_env: str = "local"  # local, docker, cloud-run
    disable_telemetry: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
