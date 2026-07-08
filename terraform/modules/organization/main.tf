terraform {
  required_version = ">= 1.6.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }
}

# Organization container with all features enabled so SCPs and trusted
# service access can be managed centrally.
resource "aws_organizations_organization" "this" {
  feature_set                   = "ALL"
  aws_service_access_principals = var.aws_service_access_principals
  enabled_policy_types          = var.enabled_policy_types
}

# Top-level organizational units under the organization root.
resource "aws_organizations_organizational_unit" "this" {
  for_each = toset(var.organizational_units)

  name      = each.value
  parent_id = aws_organizations_organization.this.roots[0].id

  tags = merge(var.tags, { "lz:ou" = each.value })
}

# Member accounts vended into their target OU.
resource "aws_organizations_account" "this" {
  for_each = var.accounts

  name      = each.value.name
  email     = each.value.email
  parent_id = aws_organizations_organizational_unit.this[each.value.organizational_unit].id

  # Keep accounts in the organization if the Terraform resource is removed.
  close_on_deletion          = false
  iam_user_access_to_billing = "ALLOW"

  tags = merge(var.tags, { "lz:account" = each.key })

  lifecycle {
    ignore_changes = [role_name]
  }
}

# Baseline guardrail: block leaving the organization from any member account.
resource "aws_organizations_policy" "deny_leave_org" {
  name        = "${var.organization_name}-deny-leave-organization"
  description = "Prevents member accounts from leaving the organization."
  type        = "SERVICE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "DenyLeaveOrganization"
        Effect   = "Deny"
        Action   = ["organizations:LeaveOrganization"]
        Resource = "*"
      },
    ]
  })

  tags = var.tags
}

resource "aws_organizations_policy_attachment" "deny_leave_org" {
  policy_id = aws_organizations_policy.deny_leave_org.id
  target_id = aws_organizations_organization.this.roots[0].id
}

# Optional region-restriction SCP applied to the workloads OU.
resource "aws_organizations_policy" "region_restriction" {
  count = length(var.deny_regions) > 0 ? 1 : 0

  name        = "${var.organization_name}-region-restriction"
  description = "Denies API calls outside the approved regions."
  type        = "SERVICE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyUnapprovedRegions"
        Effect    = "Deny"
        NotAction = ["iam:*", "organizations:*", "sts:*", "cloudfront:*", "route53:*"]
        Resource  = "*"
        Condition = {
          StringNotEquals = {
            "aws:RequestedRegion" = var.deny_regions
          }
        }
      },
    ]
  })

  tags = var.tags
}

resource "aws_organizations_policy_attachment" "region_restriction" {
  count = length(var.deny_regions) > 0 ? 1 : 0

  policy_id = aws_organizations_policy.region_restriction[0].id
  target_id = aws_organizations_organizational_unit.this["Workloads"].id
}
