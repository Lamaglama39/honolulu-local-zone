terraform {
  required_version = ">= 1.10.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 6.75.0"
    }
  }
}

provider "aws" {
  # ホノルルLocal Zoneの親リージョンはオレゴン。Local ZoneのリソースもオレゴンのAPIで作る。
  region = "us-west-2"

  default_tags {
    tags = {
      Project = var.name_prefix
    }
  }
}

# CloudFrontで使うACM証明書とWAFのWeb ACLは、us-east-1に作る必要がある。
provider "aws" {
  alias  = "us_east_1"
  region = "us-east-1"

  default_tags {
    tags = {
      Project = var.name_prefix
    }
  }
}
