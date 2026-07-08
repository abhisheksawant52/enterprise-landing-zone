terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }

  # Remote state backend. Configure per environment with a partial backend
  # config file, e.g.:
  #   terraform init -backend-config=environments/dev/backend.hcl
  #
  # backend "s3" {
  #   bucket         = "enterprise-lz-tfstate"
  #   key            = "landing-zone/terraform.tfstate"
  #   region         = "us-east-1"
  #   dynamodb_table = "enterprise-lz-tflock"
  #   encrypt        = true
  # }
}
