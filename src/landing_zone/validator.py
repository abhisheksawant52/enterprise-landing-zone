"""Pure-logic validation of a landing-zone specification.

The validator produces a list of :class:`Finding` objects rather than raising,
so callers (CLI, CI) can render every problem at once. This module has no
network or cloud dependencies and is fully unit-testable.
"""

from __future__ import annotations

import ipaddress
from dataclasses import dataclass
from enum import Enum

from .spec import REQUIRED_OUS, LandingZoneSpec


class Severity(str, Enum):
    """Severity levels for validation findings."""

    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True)
class Finding:
    """A single validation result."""

    severity: Severity
    code: str
    message: str

    def __str__(self) -> str:
        return f"[{self.severity.value.upper()}] {self.code}: {self.message}"


def cidrs_overlap(a: str, b: str) -> bool:
    """Return ``True`` if two IPv4/IPv6 CIDR blocks overlap.

    Raises:
        ValueError: if either argument is not a valid network.
    """
    net_a = ipaddress.ip_network(a, strict=False)
    net_b = ipaddress.ip_network(b, strict=False)
    return net_a.overlaps(net_b)


def find_overlapping_cidrs(cidrs: list[str]) -> list[tuple[str, str]]:
    """Return all unordered pairs of overlapping CIDR blocks."""
    pairs: list[tuple[str, str]] = []
    for i in range(len(cidrs)):
        for j in range(i + 1, len(cidrs)):
            if cidrs_overlap(cidrs[i], cidrs[j]):
                pairs.append((cidrs[i], cidrs[j]))
    return pairs


def validate_spec(spec: LandingZoneSpec) -> list[Finding]:
    """Validate a landing-zone spec and return all findings.

    Checks performed:
      * required OUs are present,
      * every account references a declared OU,
      * account root emails are unique,
      * the VPC CIDR is a valid, private network,
      * the VPC CIDR does not overlap approved region CIDRs (n/a placeholder).
    """
    findings: list[Finding] = []

    # Required organizational units.
    declared_ous = set(spec.organizational_units)
    for required in REQUIRED_OUS:
        if required not in declared_ous:
            findings.append(
                Finding(
                    Severity.ERROR,
                    "OU_MISSING",
                    f"required organizational unit {required!r} is not declared",
                )
            )

    # Accounts must reference declared OUs.
    for account in spec.accounts:
        if account.organizational_unit not in declared_ous:
            findings.append(
                Finding(
                    Severity.ERROR,
                    "ACCOUNT_OU_UNKNOWN",
                    f"account {account.name!r} references undeclared OU "
                    f"{account.organizational_unit!r}",
                )
            )

    # Account emails must be unique.
    seen: dict[str, str] = {}
    for account in spec.accounts:
        email = account.email.lower()
        if email in seen:
            findings.append(
                Finding(
                    Severity.ERROR,
                    "EMAIL_DUPLICATE",
                    f"email {email!r} is used by both {seen[email]!r} and {account.name!r}",
                )
            )
        else:
            seen[email] = account.name

    # VPC CIDR sanity.
    try:
        network = ipaddress.ip_network(spec.network.vpc_cidr, strict=False)
        if not network.is_private:
            findings.append(
                Finding(
                    Severity.WARNING,
                    "CIDR_PUBLIC",
                    f"VPC CIDR {spec.network.vpc_cidr!r} is not in a private range",
                )
            )
        if network.prefixlen > 24:
            findings.append(
                Finding(
                    Severity.WARNING,
                    "CIDR_SMALL",
                    f"VPC CIDR {spec.network.vpc_cidr!r} is smaller than /24",
                )
            )
    except ValueError as exc:
        findings.append(
            Finding(
                Severity.ERROR,
                "CIDR_INVALID",
                f"invalid VPC CIDR {spec.network.vpc_cidr!r}: {exc}",
            )
        )

    return findings


def has_errors(findings: list[Finding]) -> bool:
    """Return ``True`` if any finding is an error."""
    return any(f.severity is Severity.ERROR for f in findings)
