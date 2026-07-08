# Enterprise Landing Zone

A Terraform AWS landing zone with a Python orchestration layer that renders,
validates, and drives the infrastructure from a single declarative spec.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/enterprise-landing-zone/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/enterprise-landing-zone/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Terraform](https://img.shields.io/badge/terraform-%3E%3D1.6-844fba.svg)](https://www.terraform.io/)

## Overview

`enterprise-landing-zone` establishes the foundational, multi-account footprint
that every workload account is expected to inherit on AWS: an organization with
governed organizational units and service control policies, a shared network
baseline, and an always-on security baseline (audit logging, configuration
recording, threat detection, and an IAM password policy).

Terraform is the centerpiece. A composable root module wires together three
reusable submodules — `organization`, `network`, and `security-baseline` — and
per-environment configuration lives under `terraform/environments/`.

A thin Python orchestrator sits on top. It parses a landing-zone specification
(YAML), validates it with pure, testable logic (non-overlapping CIDRs, unique
account emails, required OUs), renders the corresponding `terraform.tfvars`, and
shells out to `terraform plan`/`apply`. This gives platform teams a guardrail: a
spec is checked for coherence before a single resource is touched. The design is
AWS Landing Zone-style today, with room to extend toward multi-cloud.

## Architecture

```mermaid
flowchart TD
    spec[landing-zone.yaml spec] --> cli[landing-zone CLI]
    cli --> validator[validator - CIDRs, emails, OUs]
    cli --> renderer[renderer - tfvars]
    renderer --> tfvars[(generated.tfvars)]
    cli --> tf[terraform plan / apply]
    tfvars --> tf

    subgraph Terraform[Terraform root module]
        tf --> org[module: organization]
        tf --> net[module: network]
        tf --> sec[module: security-baseline]
    end

    org --> aws_org[AWS Organizations - OUs, accounts, SCPs]
    net --> vpc[VPC, subnets, NAT, flow logs]
    sec --> guard[CloudTrail, Config, GuardDuty, S3 logs, IAM policy]
```

Components:

- **CLI (`landing_zone.cli`)** — Click entrypoint exposing `validate`, `render`,
  `plan`, and `apply`.
- **Validator (`landing_zone.validator`)** — pure functions returning findings.
- **Renderer (`landing_zone.renderer`)** — spec to HCL/JSON `tfvars`.
- **Orchestrator (`landing_zone.orchestrator`)** — ties it together and drives
  Terraform.
- **Terraform modules** — `organization`, `network`, `security-baseline`.

## Features

- AWS Organizations with OUs, vended member accounts, and guardrail SCPs
  (deny-leave-organization and optional region restriction).
- Multi-AZ VPC baseline with public/private subnets, optional NAT gateway, and
  VPC flow logs to CloudWatch.
- Security baseline: organization CloudTrail, AWS Config recorder, GuardDuty
  detector, IAM account password policy, and an encrypted, versioned S3 log
  bucket with a least-privilege bucket policy.
- Per-environment `dev`/`prod` tfvars and partial S3 backend configuration.
- Declarative spec with pre-flight validation (non-overlapping CIDRs, unique
  account emails, required OUs present).
- CLI-driven render/plan/apply workflow with structured logging.

## Tech Stack

- **Infrastructure:** Terraform >= 1.6, AWS provider >= 5.0.
- **Orchestrator:** Python 3.11+, pydantic v2, pydantic-settings, Click, PyYAML.
- **Quality:** ruff, black, pytest, pre-commit, `pre-commit-terraform`.
- **CI:** GitHub Actions (lint, test matrix, Terraform fmt/validate).

## Getting Started

### Prerequisites

- Python 3.11 or newer
- Terraform >= 1.6
- AWS credentials for an account that can manage the organization (only needed
  for `plan`/`apply`)

### Install

```bash
make install          # editable install with dev extras
cp .env.example .env  # adjust orchestrator settings
```

### Configure

Describe your landing zone in a spec (see `examples/landing-zone.yaml`), then
point `LZ_SPEC_FILE` at it (or pass `--spec`).

### Run

```bash
# Validate the spec (non-overlapping CIDRs, unique emails, required OUs)
landing-zone validate --spec examples/landing-zone.yaml

# Render terraform.tfvars for an environment
landing-zone --environment dev render

# Plan / apply (drives terraform under terraform/)
landing-zone --environment dev plan
landing-zone --environment prod apply --auto-approve
```

Terraform can also be driven directly:

```bash
make tf-fmt
terraform -chdir=terraform init -backend-config=environments/dev/backend.hcl
terraform -chdir=terraform plan -var-file=environments/dev/terraform.tfvars
```

## Project Structure

```text
enterprise-landing-zone/
├── src/landing_zone/          # Python orchestration package
│   ├── cli.py                 # Click CLI (validate/render/plan/apply)
│   ├── config.py              # pydantic-settings configuration
│   ├── logging_config.py      # logging setup
│   ├── spec.py                # pydantic spec models + YAML loader
│   ├── validator.py           # pure validation logic + findings
│   ├── renderer.py            # spec -> tfvars renderer
│   └── orchestrator.py        # ties validate/render/terraform together
├── terraform/
│   ├── main.tf                # composes the three modules
│   ├── variables.tf outputs.tf versions.tf providers.tf
│   ├── terraform.tfvars.example
│   ├── modules/
│   │   ├── organization/      # AWS Organizations, OUs, accounts, SCPs
│   │   ├── network/           # VPC, subnets, NAT, flow logs
│   │   └── security-baseline/ # CloudTrail, Config, GuardDuty, S3, IAM policy
│   └── environments/
│       ├── dev/               # tfvars + backend.hcl
│       └── prod/              # tfvars + backend.hcl
├── examples/landing-zone.yaml # sample spec
├── tests/                     # pytest: CIDR overlap + spec validation
└── .github/workflows/ci.yml   # lint, test, terraform jobs
```

## Configuration

Orchestrator settings are read from environment variables (prefix `LZ_`) or a
local `.env` file.

| Variable              | Description                                    | Default                      |
| --------------------- | ---------------------------------------------- | ---------------------------- |
| `LZ_SPEC_FILE`        | Path to the landing-zone spec YAML             | `examples/landing-zone.yaml` |
| `LZ_TERRAFORM_DIR`    | Directory of the root Terraform module         | `terraform`                  |
| `LZ_ENVIRONMENT`      | Target environment (`dev`/`prod`)              | `dev`                        |
| `LZ_TERRAFORM_BINARY` | Terraform executable name/path                 | `terraform`                  |
| `LZ_LOG_LEVEL`        | Log level (`DEBUG`..`ERROR`)                   | `INFO`                       |
| `LZ_LOG_JSON`         | Emit logs as JSON                              | `false`                      |
| `AWS_REGION`          | Region used by Terraform (example placeholder) | `us-east-1`                  |

## Deployment

Each environment uses a partial S3 backend so state is isolated:

```bash
terraform -chdir=terraform init \
  -backend-config=environments/prod/backend.hcl
terraform -chdir=terraform apply \
  -var-file=environments/prod/terraform.tfvars
```

The backend block in `terraform/versions.tf` is intentionally commented out so
the repository initializes with a local backend for `fmt`/`validate` in CI.
Uncomment and supply the per-environment `backend.hcl` to enable remote state.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and our
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Security

Please report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
