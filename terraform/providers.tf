provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      "lz:managed-by"  = "terraform"
      "lz:project"     = var.organization_name
      "lz:environment" = var.environment
    }
  }
}
