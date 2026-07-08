output "organization_id" {
  description = "The AWS organization identifier."
  value       = module.organization.organization_id
}

output "organizational_unit_ids" {
  description = "Map of OU name to identifier."
  value       = module.organization.organizational_unit_ids
}

output "account_ids" {
  description = "Map of logical account key to account id."
  value       = module.organization.account_ids
}

output "vpc_id" {
  description = "Identifier of the shared landing-zone VPC."
  value       = module.network.vpc_id
}

output "private_subnet_ids" {
  description = "Private subnet identifiers in the shared VPC."
  value       = module.network.private_subnet_ids
}

output "log_bucket_arn" {
  description = "ARN of the central audit-log S3 bucket."
  value       = module.security_baseline.log_bucket_arn
}

output "cloudtrail_arn" {
  description = "ARN of the organization CloudTrail."
  value       = module.security_baseline.cloudtrail_arn
}
