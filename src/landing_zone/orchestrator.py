"""High-level orchestration: validate, render, and drive Terraform.

The :class:`Orchestrator` ties together the spec, validator, renderer, and a
Terraform subprocess driver. Terraform commands are constructed and shelled
out; they are not required to succeed in a test or CI context.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from .config import Settings
from .logging_config import get_logger
from .renderer import render_tfvars
from .spec import LandingZoneSpec
from .validator import Finding, has_errors, validate_spec

logger = get_logger(__name__)


class OrchestratorError(RuntimeError):
    """Raised when an orchestration step fails."""


class Orchestrator:
    """Coordinates validation, rendering, and Terraform execution."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def load_spec(self) -> LandingZoneSpec:
        """Load the landing-zone spec referenced by settings."""
        logger.info("Loading spec from %s", self._settings.spec_file)
        return LandingZoneSpec.from_yaml(self._settings.spec_file)

    def validate(self, spec: LandingZoneSpec | None = None) -> list[Finding]:
        """Validate the spec and return findings."""
        spec = spec or self.load_spec()
        findings = validate_spec(spec)
        logger.info("Validation produced %d finding(s)", len(findings))
        return findings

    def render(self, spec: LandingZoneSpec | None = None) -> Path:
        """Render tfvars for the current environment and return the path."""
        spec = spec or self.load_spec()
        findings = validate_spec(spec)
        if has_errors(findings):
            raise OrchestratorError(
                f"refusing to render: {sum(1 for f in findings if f.severity.value == 'error')} "
                "validation error(s)"
            )

        target = self._settings.tfvars_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_tfvars(spec), encoding="utf-8")
        logger.info("Rendered tfvars to %s", target)
        return target

    def plan(self, spec: LandingZoneSpec | None = None) -> list[str]:
        """Render tfvars and run ``terraform plan``. Returns the command run."""
        tfvars = self.render(spec)
        return self._terraform(["plan", f"-var-file={tfvars.resolve()}"])

    def apply(self, spec: LandingZoneSpec | None = None, *, auto_approve: bool = False) -> list[str]:
        """Render tfvars and run ``terraform apply``. Returns the command run."""
        tfvars = self.render(spec)
        args = ["apply", f"-var-file={tfvars.resolve()}"]
        if auto_approve:
            args.append("-auto-approve")
        return self._terraform(args)

    def _terraform(self, args: list[str]) -> list[str]:
        """Invoke terraform in the configured directory.

        Returns the fully constructed command. Execution failures are wrapped
        in :class:`OrchestratorError`.
        """
        cmd = [
            self._settings.terraform_binary,
            f"-chdir={self._settings.terraform_dir}",
            *args,
        ]
        logger.info("Running: %s", " ".join(cmd))
        try:
            subprocess.run(cmd, check=True)  # noqa: S603 - trusted, operator-invoked
        except FileNotFoundError as exc:
            raise OrchestratorError(f"terraform binary not found: {exc}") from exc
        except subprocess.CalledProcessError as exc:
            raise OrchestratorError(f"terraform exited with status {exc.returncode}") from exc
        return cmd
