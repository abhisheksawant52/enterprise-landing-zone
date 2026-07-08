# Partial backend config for the prod environment.
# Usage: terraform init -backend-config=environments/prod/backend.hcl
bucket         = "enterprise-lz-tfstate-prod"
key            = "landing-zone/prod/terraform.tfstate"
region         = "us-east-1"
dynamodb_table = "enterprise-lz-tflock-prod"
encrypt        = true
