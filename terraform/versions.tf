terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.4"
    }
  }

  # Phase 1: local state (running from your machine).
  # Phase 3 (GitHub Actions pipeline): uncomment and create the bucket first.
  # backend "s3" {
  #   bucket       = "radar-milhas-tfstate-<unique-suffix>"
  #   key          = "radar-milhas/terraform.tfstate"
  #   region       = "us-east-1"
  #   encrypt      = true
  #   use_lockfile = true
  # }
}

provider "aws" {
  region  = var.region
  profile = var.aws_profile

  default_tags {
    tags = {
      Project   = "radar-milhas"
      ManagedBy = "terraform"
    }
  }
}
