organization_name = "enterprise-lz"
environment       = "dev"
aws_region        = "us-east-1"

organizational_units = ["Security", "Infrastructure", "Workloads", "Sandbox"]

accounts = {
  sandbox-dev = {
    name                = "Sandbox Dev"
    email               = "aws+sandbox-dev@example.com"
    organizational_unit = "Sandbox"
  }
}

deny_regions = ["us-east-1", "us-west-2"]

vpc_cidr           = "10.10.0.0/16"
availability_zones = ["us-east-1a", "us-east-1b"]
enable_nat_gateway = false

log_bucket_name  = "enterprise-lz-audit-logs-dev-000000000000"
enable_guardduty = true

tags = {
  "cost-center" = "platform"
  "owner"       = "cloud-foundations"
}
