"""Unit tests for CIDR-overlap logic and spec validation."""

import pytest

from landing_zone.spec import AccountSpec, LandingZoneSpec, NetworkSpec
from landing_zone.validator import (
    Severity,
    cidrs_overlap,
    find_overlapping_cidrs,
    has_errors,
    validate_spec,
)


def _spec(**overrides) -> LandingZoneSpec:
    base = {
        "organization_name": "enterprise-lz",
        "environment": "dev",
        "organizational_units": ["Security", "Infrastructure", "Workloads"],
        "accounts": [
            AccountSpec(
                name="Security Audit",
                email="aws+audit@example.com",
                organizational_unit="Security",
            )
        ],
        "network": NetworkSpec(
            vpc_cidr="10.0.0.0/16",
            availability_zones=["us-east-1a", "us-east-1b"],
        ),
        "log_bucket_name": "enterprise-lz-logs",
    }
    base.update(overrides)
    return LandingZoneSpec(**base)


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ("10.0.0.0/16", "10.0.1.0/24", True),
        ("10.0.0.0/16", "10.1.0.0/16", False),
        ("10.0.0.0/8", "10.255.0.0/16", True),
        ("192.168.0.0/24", "192.168.1.0/24", False),
    ],
)
def test_cidrs_overlap(a: str, b: str, expected: bool) -> None:
    assert cidrs_overlap(a, b) is expected


def test_find_overlapping_cidrs() -> None:
    cidrs = ["10.0.0.0/16", "10.0.5.0/24", "10.1.0.0/16"]
    pairs = find_overlapping_cidrs(cidrs)
    assert pairs == [("10.0.0.0/16", "10.0.5.0/24")]


def test_valid_spec_has_no_errors() -> None:
    findings = validate_spec(_spec())
    assert not has_errors(findings)


def test_missing_required_ou_is_error() -> None:
    findings = validate_spec(_spec(organizational_units=["Workloads"]))
    codes = {f.code for f in findings if f.severity is Severity.ERROR}
    assert "OU_MISSING" in codes


def test_duplicate_emails_flagged() -> None:
    accounts = [
        AccountSpec(name="A", email="dup@example.com", organizational_unit="Security"),
        AccountSpec(name="B", email="dup@example.com", organizational_unit="Infrastructure"),
    ]
    findings = validate_spec(_spec(accounts=accounts))
    assert any(f.code == "EMAIL_DUPLICATE" for f in findings)


def test_account_referencing_unknown_ou() -> None:
    accounts = [
        AccountSpec(name="A", email="a@example.com", organizational_unit="Nonexistent"),
    ]
    findings = validate_spec(_spec(accounts=accounts))
    assert any(f.code == "ACCOUNT_OU_UNKNOWN" for f in findings)
