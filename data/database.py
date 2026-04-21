"""Database initialization and utility functions."""

from pathlib import Path

from config.config_loader import get_config
from data.models import DatabaseManager


def get_database_manager() -> DatabaseManager:
    """Get or create database manager based on configuration."""
    config = get_config()
    storage_config = config.get_storage_config()
    
    storage_type = storage_config.get("type", "sqlite")
    
    if storage_type == "sqlite":
        sqlite_config = storage_config.get("sqlite", {})
        db_path = sqlite_config.get("path", "./data/metrics.db")
        
        # Ensure directory exists
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        db_url = f"sqlite:///{db_path}"
    elif storage_type == "postgresql":
        pg_config = storage_config.get("postgresql", {})
        user = pg_config.get("user", "postgres")
        password = pg_config.get("password", "")
        host = pg_config.get("host", "localhost")
        port = pg_config.get("port", 5432)
        database = pg_config.get("database", "resource_optimizer")
        
        db_url = f"postgresql://{user}:{password}@{host}:{port}/{database}"
    else:
        raise ValueError(f"Unsupported storage type: {storage_type}")
    
    return DatabaseManager(db_url)


def init_database():
    """Initialize database with all required tables."""
    db_manager = get_database_manager()
    db_manager.init_db()
    return db_manager
