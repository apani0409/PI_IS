"""
Application configuration management.
Supports SQLite (development) and Oracle (production) databases.
"""
import os
from typing import Literal
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "Administrative Workload Management System"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, alias="DEBUG")
    
    # Database Configuration
    database_url: str = Field(
        default="sqlite:///./workload_management.db",
        alias="DATABASE_URL"
    )
    db_driver: Literal["sqlite", "oracle"] = Field(
        default="sqlite",
        alias="DB_DRIVER"
    )
    
    # Oracle specific settings (used when db_driver is "oracle")
    oracle_user: str = Field(default="", alias="ORACLE_USER")
    oracle_password: str = Field(default="", alias="ORACLE_PASSWORD")
    oracle_host: str = Field(default="localhost", alias="ORACLE_HOST")
    oracle_port: int = Field(default=1521, alias="ORACLE_PORT")
    oracle_database: str = Field(default="XEPDB1", alias="ORACLE_DATABASE")
    
    # SQLAlchemy
    sqlalchemy_echo: bool = Field(default=False, alias="SQLALCHEMY_ECHO")
    pool_size: int = Field(default=10, alias="POOL_SIZE")
    max_overflow: int = Field(default=20, alias="MAX_OVERFLOW")
    
    # JWT Configuration
    secret_key: str = Field(
        default="your-secret-key-change-in-production",
        alias="SECRET_KEY"
    )
    algorithm: str = Field(default="HS256", alias="ALGORITHM")
    access_token_expire_minutes: int = Field(default=60, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # CORS
    allowed_origins: list[str] = Field(
        default=["http://localhost:5173", "http://localhost:3000"],
        alias="ALLOWED_ORIGINS"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = True

    def get_database_url(self) -> str:
        """
        Get the appropriate database URL based on configuration.
        
        Returns:
            str: SQLAlchemy database URL
        """
        if self.db_driver == "oracle":
            return self._get_oracle_url()
        elif self.db_driver == "sqlite":
            return self.database_url
        else:
            raise ValueError(f"Unsupported database driver: {self.db_driver}")
    
    def _get_oracle_url(self) -> str:
        """
        Build Oracle connection URL.
        
        Returns:
            str: Oracle connection URL
            
        Raises:
            ValueError: If required Oracle credentials are missing
        """
        if not all([self.oracle_user, self.oracle_password, self.oracle_host, self.oracle_database]):
            raise ValueError(
                "Oracle credentials are required when using Oracle database. "
                "Please set ORACLE_USER, ORACLE_PASSWORD, ORACLE_HOST, and ORACLE_DATABASE."
            )
        
        return (
            f"oracle+oracledb://{self.oracle_user}:{self.oracle_password}"
            f"@{self.oracle_host}:{self.oracle_port}/{self.oracle_database}"
        )


settings = Settings()
