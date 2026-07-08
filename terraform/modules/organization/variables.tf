variable "organization_name" {
  description = "Human-readable name of the AWS organization (used for tagging)."
  type        = string
}

variable "aws_service_access_principals" {
  description = "AWS service principals granted trusted access in the organization."
  type        = list(string)
  default = [
    "cloudtrail.amazonaws.com",
    "config.amazonaws.com",
    "guardduty.amazonaws.com",
    "sso.amazonaws.com",
  ]
}

variable "enabled_policy_types" {
  description = "Organization policy types to enable at the root."
  type        = list(string)
  default     = ["SERVICE_CONTROL_POLICY", "TAG_POLICY"]
}

variable "organizational_units" {
  description = "Top-level organizational units to create under the org root."
  type        = list(string)
  default     = ["Security", "Infrastructure", "Workloads", "Sandbox"]
}

variable "accounts" {
  description = "Member accounts to create, keyed by a logical identifier."
  type = map(object({
    name                = string
    email               = string
    organizational_unit = string
  }))
  default = {}
}

variable "deny_regions" {
  description = "Regions to deny in the region-restriction SCP. Empty disables the SCP."
  type        = list(string)
  default     = []
}

variable "tags" {
  description = "Tags applied to taggable organization resources."
  type        = map(string)
  default     = {}
}
