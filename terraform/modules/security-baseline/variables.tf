variable "name" {
  description = "Name prefix for security-baseline resources."
  type        = string
}

variable "log_bucket_name" {
  description = "Globally unique S3 bucket name for CloudTrail and Config logs."
  type        = string
}

variable "log_retention_days" {
  description = "Days to retain log objects before expiration."
  type        = number
  default     = 365
}

variable "enable_guardduty" {
  description = "Whether to enable a GuardDuty detector."
  type        = bool
  default     = true
}

variable "password_policy" {
  description = "IAM account password policy settings."
  type = object({
    minimum_length        = number
    require_symbols       = bool
    require_numbers       = bool
    require_uppercase     = bool
    require_lowercase     = bool
    max_age_days          = number
    reuse_prevention      = number
    allow_users_to_change = bool
  })
  default = {
    minimum_length        = 14
    require_symbols       = true
    require_numbers       = true
    require_uppercase     = true
    require_lowercase     = true
    max_age_days          = 90
    reuse_prevention      = 24
    allow_users_to_change = true
  }
}

variable "tags" {
  description = "Tags applied to security-baseline resources."
  type        = map(string)
  default     = {}
}
