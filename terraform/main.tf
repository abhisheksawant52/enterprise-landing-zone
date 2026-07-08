locals {
  common_tags = merge(var.tags, {
    "lz:organization" = var.organization_name
    "lz:environment"  = var.environment
  })
}

module "organization" {
  source = "./modules/organization"

  organization_name    = var.organization_name
  organizational_units = var.organizational_units
  accounts             = var.accounts
  deny_regions         = var.deny_regions

  tags = local.common_tags
}

module "network" {
  source = "./modules/network"

  name               = "${var.organization_name}-${var.environment}"
  vpc_cidr           = var.vpc_cidr
  availability_zones = var.availability_zones
  enable_nat_gateway = var.enable_nat_gateway

  tags = local.common_tags
}

module "security_baseline" {
  source = "./modules/security-baseline"

  name             = "${var.organization_name}-${var.environment}"
  log_bucket_name  = var.log_bucket_name
  enable_guardduty = var.enable_guardduty

  tags = local.common_tags
}
