# Partial backend config for the dev environment.
# Usage: terraform init -backend-config=environments/dev/backend.hcl
bucket         = "enterprise-lz-tfstate-dev"
key            = "landing-zone/dev/terraform.tfstate"
region         = "us-east-1"
dynamodb_table = "enterprise-lz-tflock-dev"
encrypt        = true
