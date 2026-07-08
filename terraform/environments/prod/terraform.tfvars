organization_name = "enterprise-lz"
environment       = "prod"
aws_region        = "us-east-1"

organizational_units = ["Security", "Infrastructure", "Workloads", "Sandbox"]

accounts = {
  security-audit = {
    name                = "Security Audit"
    email               = "aws+security-audit@example.com"
    organizational_unit = "Security"
  }
  shared-network = {
    name                = "Shared Network"
    email               = "aws+shared-network@example.com"
    organizational_unit = "Infrastructure"
  }
  workloads-prod = {
    name                = "Workloads Prod"
    email               = "aws+workloads-prod@example.com"
    organizational_unit = "Workloads"
  }
}

deny_regions = ["us-east-1", "us-west-2"]

vpc_cidr           = "10.20.0.0/16"
availability_zones = ["us-east-1a", "us-east-1b", "us-east-1c"]
enable_nat_gateway = true

log_bucket_name  = "enterprise-lz-audit-logs-prod-000000000000"
enable_guardduty = true

tags = {
  "cost-center" = "platform"
  "owner"       = "cloud-foundations"
}
