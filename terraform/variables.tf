variable "organization_name" {
  description = "Human-readable name of the landing zone / AWS organization."
  type        = string
  default     = "enterprise-lz"
}

variable "environment" {
  description = "Deployment environment (dev, prod, ...)."
  type        = string

  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "environment must be one of: dev, prod."
  }
}

variable "aws_region" {
  description = "Primary AWS region for the landing zone."
  type        = string
  default     = "us-east-1"
}

variable "organizational_units" {
  description = "Top-level organizational units to create."
  type        = list(string)
  default     = ["Security", "Infrastructure", "Workloads", "Sandbox"]
}

variable "accounts" {
  description = "Member accounts to vend, keyed by a logical identifier."
  type = map(object({
    name                = string
    email               = string
    organizational_unit = string
  }))
  default = {}
}

variable "deny_regions" {
  description = "Approved regions for the region-restriction SCP. Empty disables it."
  type        = list(string)
  default     = []
}

variable "vpc_cidr" {
  description = "CIDR block for the landing-zone shared VPC."
  type        = string
  default     = "10.0.0.0/16"
}

variable "availability_zones" {
  description = "Availability zones for the shared VPC subnets."
  type        = list(string)
  default     = ["us-east-1a", "us-east-1b", "us-east-1c"]
}

variable "enable_nat_gateway" {
  description = "Provision a NAT gateway for private subnet egress."
  type        = bool
  default     = true
}

variable "log_bucket_name" {
  description = "Globally unique S3 bucket name for CloudTrail and Config logs."
  type        = string
}

variable "enable_guardduty" {
  description = "Enable a GuardDuty detector in the security baseline."
  type        = bool
  default     = true
}

variable "tags" {
  description = "Additional tags applied to all resources."
  type        = map(string)
  default     = {}
}
