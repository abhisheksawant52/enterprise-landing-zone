output "organization_id" {
  description = "The AWS organization identifier."
  value       = aws_organizations_organization.this.id
}

output "organization_root_id" {
  description = "The root identifier of the organization."
  value       = aws_organizations_organization.this.roots[0].id
}

output "organizational_unit_ids" {
  description = "Map of OU name to its identifier."
  value       = { for name, ou in aws_organizations_organizational_unit.this : name => ou.id }
}

output "account_ids" {
  description = "Map of logical account key to its 12-digit account id."
  value       = { for key, acct in aws_organizations_account.this : key => acct.id }
}
