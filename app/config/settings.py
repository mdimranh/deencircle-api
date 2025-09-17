"""
Application Settings Configuration
Using Pydantic for environment-based configuration management
"""

import secrets
from functools import lru_cache
from typing import List, Optional, Union

from pydantic import AnyHttpUrl, EmailStr, Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """

    # ===== PROJECT INFORMATION =====
    PROJECT_NAME: str = "eCommerce API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = (
        "A scalable eCommerce backend API built with FastAPI and PostgreSQL"
    )
    API_V1_STR: str = "/api/v1"

    # ===== ENVIRONMENT =====
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=True, env="DEBUG")

    # ===== SERVER CONFIGURATION =====
    SERVER_NAME: Optional[str] = Field(default=None, env="SERVER_NAME")
    SERVER_HOST: str = Field(default="localhost", env="SERVER_HOST")
    SERVER_PORT: int = Field(default=8000, env="SERVER_PORT")

    # ===== SECURITY =====
    SECRET_KEY: str = Field(
        default_factory=lambda: secrets.token_urlsafe(32), env="SECRET_KEY"
    )
    ALGORITHM: str = Field(default="HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES"
    )
    REFRESH_TOKEN_EXPIRE_MINUTES: int = Field(
        default=60 * 24 * 7, env="REFRESH_TOKEN_EXPIRE_MINUTES"
    )  # 7 days

    # Password requirements
    PASSWORD_MIN_LENGTH: int = Field(default=8, env="PASSWORD_MIN_LENGTH")
    PASSWORD_REQUIRE_UPPERCASE: bool = Field(
        default=True, env="PASSWORD_REQUIRE_UPPERCASE"
    )
    PASSWORD_REQUIRE_LOWERCASE: bool = Field(
        default=True, env="PASSWORD_REQUIRE_LOWERCASE"
    )
    PASSWORD_REQUIRE_NUMBERS: bool = Field(default=True, env="PASSWORD_REQUIRE_NUMBERS")
    PASSWORD_REQUIRE_SPECIAL: bool = Field(default=True, env="PASSWORD_REQUIRE_SPECIAL")

    # ===== DATABASE CONFIGURATION =====
    # PostgreSQL
    POSTGRES_SERVER: str = Field(..., env="POSTGRES_SERVER")
    POSTGRES_USER: str = Field(..., env="POSTGRES_USER")
    POSTGRES_PASSWORD: str = Field(..., env="POSTGRES_PASSWORD")
    POSTGRES_DB: str = Field(..., env="POSTGRES_DB")
    POSTGRES_PORT: int = Field(default=5432, env="POSTGRES_PORT")

    # Database connection settings
    DATABASE_POOL_SIZE: int = Field(default=5, env="DATABASE_POOL_SIZE")
    DATABASE_MAX_OVERFLOW: int = Field(default=10, env="DATABASE_MAX_OVERFLOW")
    DATABASE_POOL_TIMEOUT: int = Field(default=30, env="DATABASE_POOL_TIMEOUT")
    DATABASE_POOL_RECYCLE: int = Field(default=3600, env="DATABASE_POOL_RECYCLE")

    @property
    def DATABASE_URL(self) -> str:
        """Construct database URL from components"""
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        """Construct async database URL from components"""
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # ===== REDIS CONFIGURATION =====
    REDIS_HOST: str = Field(default="localhost", env="REDIS_HOST")
    REDIS_PORT: int = Field(default=6379, env="REDIS_PORT")
    REDIS_PASSWORD: Optional[str] = Field(default=None, env="REDIS_PASSWORD")
    REDIS_DB: int = Field(default=0, env="REDIS_DB")

    @property
    def REDIS_URL(self) -> str:
        """Construct Redis URL"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # ===== CORS CONFIGURATION =====
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = Field(
        default=[], env="BACKEND_CORS_ORIGINS"
    )

    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Trusted hosts for security
    ALLOWED_HOSTS: List[str] = Field(
        default=["localhost", "127.0.0.1"], env="ALLOWED_HOSTS"
    )

    @validator("ALLOWED_HOSTS", pre=True)
    def assemble_allowed_hosts(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # ===== EMAIL CONFIGURATION =====
    SMTP_TLS: bool = Field(default=True, env="SMTP_TLS")
    SMTP_PORT: Optional[int] = Field(default=587, env="SMTP_PORT")
    SMTP_HOST: Optional[str] = Field(default=None, env="SMTP_HOST")
    SMTP_USER: Optional[str] = Field(default=None, env="SMTP_USER")
    SMTP_PASSWORD: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    EMAILS_FROM_EMAIL: Optional[EmailStr] = Field(default=None, env="EMAILS_FROM_EMAIL")
    EMAILS_FROM_NAME: Optional[str] = Field(default=None, env="EMAILS_FROM_NAME")

    @validator("EMAILS_FROM_NAME")
    def get_project_name(cls, v: Optional[str], values: dict) -> str:
        if not v:
            return values.get("PROJECT_NAME", "eCommerce API")
        return v

    # Email templates
    EMAIL_RESET_TOKEN_EXPIRE_HOURS: int = Field(
        default=48, env="EMAIL_RESET_TOKEN_EXPIRE_HOURS"
    )
    EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS: int = Field(
        default=24, env="EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS"
    )

    # ===== SMS CONFIGURATION =====
    BULKSMS_API_KEY: Optional[str] = Field(default=None, env="BULKSMS_API_KEY")
    BULKSMS_SENDER_ID: Optional[str] = Field(default=None, env="BULKSMS_SENDER_ID")

    # ===== FILE STORAGE =====
    UPLOAD_FOLDER: str = Field(default="uploads", env="UPLOAD_FOLDER")
    MAX_FILE_SIZE: int = Field(default=10 * 1024 * 1024, env="MAX_FILE_SIZE")  # 10MB
    ALLOWED_FILE_EXTENSIONS: List[str] = Field(
        default=["jpg", "jpeg", "png", "gif", "pdf", "doc", "docx"],
        env="ALLOWED_FILE_EXTENSIONS",
    )

    # AWS S3 Configuration (optional)
    AWS_ACCESS_KEY_ID: Optional[str] = Field(default=None, env="AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: Optional[str] = Field(
        default=None, env="AWS_SECRET_ACCESS_KEY"
    )
    AWS_S3_BUCKET: Optional[str] = Field(default=None, env="AWS_S3_BUCKET")
    AWS_REGION: str = Field(default="us-east-1", env="AWS_REGION")

    # ===== RATE LIMITING =====
    ENABLE_RATE_LIMITING: bool = Field(default=True, env="ENABLE_RATE_LIMITING")
    RATE_LIMIT_CALLS: int = Field(default=100, env="RATE_LIMIT_CALLS")
    RATE_LIMIT_PERIOD: int = Field(default=60, env="RATE_LIMIT_PERIOD")  # seconds

    # ===== LOGGING =====
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FORMAT: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s", env="LOG_FORMAT"
    )
    ENABLE_ACCESS_LOG: bool = Field(default=True, env="ENABLE_ACCESS_LOG")

    # ===== MONITORING & ANALYTICS =====
    ENABLE_METRICS: bool = Field(default=False, env="ENABLE_METRICS")
    SENTRY_DSN: Optional[str] = Field(default=None, env="SENTRY_DSN")

    # ===== PAYMENT GATEWAYS =====
    # Stripe
    STRIPE_PUBLIC_KEY: Optional[str] = Field(default=None, env="STRIPE_PUBLIC_KEY")
    STRIPE_SECRET_KEY: Optional[str] = Field(default=None, env="STRIPE_SECRET_KEY")
    STRIPE_WEBHOOK_SECRET: Optional[str] = Field(
        default=None, env="STRIPE_WEBHOOK_SECRET"
    )

    # PayPal
    PAYPAL_CLIENT_ID: Optional[str] = Field(default=None, env="PAYPAL_CLIENT_ID")
    PAYPAL_CLIENT_SECRET: Optional[str] = Field(
        default=None, env="PAYPAL_CLIENT_SECRET"
    )
    PAYPAL_MODE: str = Field(default="sandbox", env="PAYPAL_MODE")  # sandbox or live

    # ===== CACHE CONFIGURATION =====
    CACHE_TTL: int = Field(default=300, env="CACHE_TTL")  # 5 minutes
    ENABLE_QUERY_CACHE: bool = Field(default=True, env="ENABLE_QUERY_CACHE")

    # ===== BUSINESS LOGIC =====
    # Order settings
    ORDER_EXPIRY_MINUTES: int = Field(default=30, env="ORDER_EXPIRY_MINUTES")
    DEFAULT_CURRENCY: str = Field(default="USD", env="DEFAULT_CURRENCY")
    SUPPORTED_CURRENCIES: List[str] = Field(
        default=["USD", "EUR", "GBP"], env="SUPPORTED_CURRENCIES"
    )

    # Tax settings
    DEFAULT_TAX_RATE: float = Field(default=0.0, env="DEFAULT_TAX_RATE")
    ENABLE_TAX_CALCULATION: bool = Field(default=True, env="ENABLE_TAX_CALCULATION")

    # Inventory settings
    LOW_STOCK_THRESHOLD: int = Field(default=10, env="LOW_STOCK_THRESHOLD")
    ENABLE_INVENTORY_TRACKING: bool = Field(
        default=True, env="ENABLE_INVENTORY_TRACKING"
    )

    # ===== EXTERNAL SERVICES =====
    # Third-party API keys
    GOOGLE_MAPS_API_KEY: Optional[str] = Field(default=None, env="GOOGLE_MAPS_API_KEY")
    SENDGRID_API_KEY: Optional[str] = Field(default=None, env="SENDGRID_API_KEY")
    TWILIO_ACCOUNT_SID: Optional[str] = Field(default=None, env="TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN: Optional[str] = Field(default=None, env="TWILIO_AUTH_TOKEN")

    # ===== SUPER USER =====
    FIRST_SUPERUSER_EMAIL: EmailStr = Field(..., env="FIRST_SUPERUSER_EMAIL")
    FIRST_SUPERUSER_PASSWORD: str = Field(..., env="FIRST_SUPERUSER_PASSWORD")

    # ===== VALIDATION =====
    @validator("ENVIRONMENT")
    def validate_environment(cls, v):
        allowed_environments = ["development", "staging", "production", "testing"]
        if v not in allowed_environments:
            raise ValueError(f"Environment must be one of: {allowed_environments}")
        return v

    @validator("LOG_LEVEL")
    def validate_log_level(cls, v):
        allowed_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed_levels:
            raise ValueError(f"Log level must be one of: {allowed_levels}")
        return v.upper()

    @validator("PAYPAL_MODE")
    def validate_paypal_mode(cls, v):
        if v not in ["sandbox", "live"]:
            raise ValueError("PayPal mode must be either 'sandbox' or 'live'")
        return v

    @validator("SECRET_KEY")
    def validate_secret_key(cls, v):
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return v

    # ===== COMPUTED PROPERTIES =====
    @property
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.ENVIRONMENT == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment"""
        return self.ENVIRONMENT == "development"

    @property
    def is_testing(self) -> bool:
        """Check if running in testing environment"""
        return self.ENVIRONMENT == "testing"

    @property
    def docs_enabled(self) -> bool:
        """Check if API documentation should be enabled"""
        return not self.is_production

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Using lru_cache to avoid re-reading environment variables on every call.
    """
    return Settings()


# Convenience function to get specific setting values
def get_database_url() -> str:
    """Get database URL"""
    return get_settings().DATABASE_URL


def get_async_database_url() -> str:
    """Get async database URL"""
    return get_settings().ASYNC_DATABASE_URL


def get_redis_url() -> str:
    """Get Redis URL"""
    return get_settings().REDIS_URL
