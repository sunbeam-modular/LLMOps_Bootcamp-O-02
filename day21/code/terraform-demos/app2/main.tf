# terraform block: contains the metadata of the code
terraform {
  required_version = ">= 1.10"
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "3.9.1"
    }

    local = {
      source  = "hashicorp/local"
      version = "2.9.1"
    }
  }
}


