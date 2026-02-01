"""Configuration management for MCP server."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Load .env file from project root
_env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(_env_path)


@dataclass
class DatabaseConfig:
    """PostgreSQL database configuration."""

    url: str

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        """Load database configuration from environment variables."""
        url = os.getenv(
            "DATABASE_URL",
            "postgresql://user:password@localhost:5433/ecommerce",
        )
        return cls(url=url)


@dataclass
class GitHubConfig:
    """GitHub API configuration."""

    token: str | None
    api_base_url: str = "https://api.github.com"

    @classmethod
    def from_env(cls) -> "GitHubConfig":
        """Load GitHub configuration from environment variables."""
        token = os.getenv("GITHUB_TOKEN")
        return cls(token=token)


@dataclass
class Config:
    """Main configuration container."""

    database: DatabaseConfig
    github: GitHubConfig

    @classmethod
    def from_env(cls) -> "Config":
        """Load all configuration from environment variables."""
        return cls(
            database=DatabaseConfig.from_env(),
            github=GitHubConfig.from_env(),
        )


# Global config instance
config = Config.from_env()
