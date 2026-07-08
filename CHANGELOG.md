# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added
- Terraform root module composing `organization`, `network`, and
  `security-baseline` submodules for an AWS landing zone.
- `organization` module: AWS Organizations, organizational units, member
  accounts, and service control policies.
- `network` module: multi-AZ VPC baseline with subnets, NAT, and VPC flow logs.
- `security-baseline` module: CloudTrail, AWS Config, GuardDuty, an IAM account
  password policy, and an encrypted S3 log bucket.
- `dev` and `prod` environment configurations with example tfvars and partial
  S3 backend config.
- Python orchestration package (`landing_zone`) with a pydantic spec model,
  CIDR/account validator, tfvars renderer, and a Terraform driver.
- Click-based CLI with `validate`, `render`, `plan`, and `apply` subcommands.
- Open-source hygiene: README, LICENSE, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT,
  CI workflow, pre-commit hooks, issue/PR templates, CODEOWNERS, and dependabot.

[0.1.0]: https://github.com/abhisheksawant52/enterprise-landing-zone/releases/tag/v0.1.0
