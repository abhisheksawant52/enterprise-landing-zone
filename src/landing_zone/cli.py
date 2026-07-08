"""Click-based command line interface for the landing-zone orchestrator."""

from __future__ import annotations

import sys
from pathlib import Path

import click

from . import __version__
from .config import get_settings
from .logging_config import configure_logging
from .orchestrator import Orchestrator, OrchestratorError
from .validator import Severity, has_errors


def _build_orchestrator(spec_file: str | None, environment: str | None) -> Orchestrator:
    settings = get_settings()
    if spec_file:
        settings.spec_file = Path(spec_file)
    if environment:
        settings.environment = environment
    configure_logging(settings.log_level, json_output=settings.log_json)
    return Orchestrator(settings)


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__, prog_name="landing-zone")
@click.option("--spec", "spec_file", type=click.Path(), default=None, help="Path to spec YAML.")
@click.option("--environment", "-e", default=None, help="Target environment (dev/prod).")
@click.pass_context
def main(ctx: click.Context, spec_file: str | None, environment: str | None) -> None:
    """Render, validate, and drive an AWS landing zone from a spec."""
    ctx.ensure_object(dict)
    ctx.obj["orchestrator"] = _build_orchestrator(spec_file, environment)


@main.command()
@click.pass_context
def validate(ctx: click.Context) -> None:
    """Validate the landing-zone spec and print findings."""
    orch: Orchestrator = ctx.obj["orchestrator"]
    findings = orch.validate()
    if not findings:
        click.secho("No issues found.", fg="green")
        return
    for finding in findings:
        color = "red" if finding.severity is Severity.ERROR else "yellow"
        click.secho(str(finding), fg=color)
    if has_errors(findings):
        sys.exit(1)


@main.command()
@click.pass_context
def render(ctx: click.Context) -> None:
    """Render Terraform tfvars from the spec."""
    orch: Orchestrator = ctx.obj["orchestrator"]
    try:
        path = orch.render()
    except OrchestratorError as exc:
        raise click.ClickException(str(exc)) from exc
    click.secho(f"Rendered {path}", fg="green")


@main.command()
@click.pass_context
def plan(ctx: click.Context) -> None:
    """Render tfvars and run ``terraform plan``."""
    orch: Orchestrator = ctx.obj["orchestrator"]
    try:
        orch.plan()
    except OrchestratorError as exc:
        raise click.ClickException(str(exc)) from exc


@main.command()
@click.option("--auto-approve", is_flag=True, help="Skip interactive approval.")
@click.pass_context
def apply(ctx: click.Context, auto_approve: bool) -> None:
    """Render tfvars and run ``terraform apply``."""
    orch: Orchestrator = ctx.obj["orchestrator"]
    try:
        orch.apply(auto_approve=auto_approve)
    except OrchestratorError as exc:
        raise click.ClickException(str(exc)) from exc


if __name__ == "__main__":  # pragma: no cover
    main()
