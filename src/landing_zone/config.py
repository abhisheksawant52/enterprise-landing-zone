"""Runtime configuration for the orchestrator, sourced from the environment.

Values are read from environment variables prefixed with ``LZ_`` or from a
local ``.env`` file. See ``.env.example`` for the full list.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Orchestrator settings loaded from environment variables / ``.env``."""

    model_config = SettingsConfigDict(
        env_prefix="LZ_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    spec_file: Path = Field(
        default=Path("examples/landing-zone.yaml"),
        description="Path to the landing-zone specification YAML.",
    )
    terraform_dir: Path = Field(
        default=Path("terraform"),
        description="Directory containing the root Terraform module.",
    )
    environment: str = Field(
        default="dev",
        description="Target environment (dev/prod).",
    )
    terraform_binary: str = Field(
        default="terraform",
        description="Name or path of the terraform executable.",
    )
    log_level: str = Field(default="INFO", description="Logging level.")
    log_json: bool = Field(default=False, description="Emit logs as JSON.")

    @property
    def tfvars_path(self) -> Path:
        """Path where rendered tfvars for the current environment are written."""
        return self.terraform_dir / "environments" / self.environment / "generated.tfvars"


def get_settings() -> Settings:
    """Return a freshly loaded :class:`Settings` instance."""
    return Settings()
