"""Pydantic models describing a landing-zone specification.

The spec is the single source of truth that the orchestrator renders into
Terraform variables and that the validator checks for internal consistency.
"""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator

# Organizational units that a compliant landing zone is expected to define.
REQUIRED_OUS: tuple[str, ...] = ("Security", "Infrastructure")


class AccountSpec(BaseModel):
    """A single AWS member account to vend into the organization."""

    name: str = Field(..., min_length=1, description="Display name of the account.")
    email: str = Field(..., description="Unique root email for the account.")
    organizational_unit: str = Field(..., description="OU the account belongs to.")

    @field_validator("email")
    @classmethod
    def _email_looks_valid(cls, value: str) -> str:
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError(f"invalid account email: {value!r}")
        return value.lower()


class NetworkSpec(BaseModel):
    """VPC baseline configuration for the shared landing-zone network."""

    vpc_cidr: str = Field(..., description="CIDR block for the shared VPC.")
    availability_zones: list[str] = Field(
        default_factory=list, description="Availability zones for subnets."
    )
    enable_nat_gateway: bool = Field(
        default=True, description="Provision a NAT gateway for private egress."
    )

    @field_validator("availability_zones")
    @classmethod
    def _at_least_two_azs(cls, value: list[str]) -> list[str]:
        if len(value) < 2:
            raise ValueError("at least two availability zones are required")
        return value


class LandingZoneSpec(BaseModel):
    """Top-level landing-zone specification."""

    organization_name: str = Field(..., min_length=1)
    environment: str = Field(default="dev")
    aws_region: str = Field(default="us-east-1")
    organizational_units: list[str] = Field(default_factory=list)
    accounts: list[AccountSpec] = Field(default_factory=list)
    deny_regions: list[str] = Field(default_factory=list)
    network: NetworkSpec
    log_bucket_name: str = Field(..., min_length=3)
    enable_guardduty: bool = Field(default=True)

    @field_validator("environment")
    @classmethod
    def _known_environment(cls, value: str) -> str:
        allowed = {"dev", "prod"}
        if value not in allowed:
            raise ValueError(f"environment must be one of {sorted(allowed)}")
        return value

    @classmethod
    def from_yaml(cls, path: str | Path) -> LandingZoneSpec:
        """Load and parse a specification from a YAML file."""
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        return cls.model_validate(data)
