terraform {
  required_providers {
    random = { source = "hashicorp/random", version = "~> 3.0" }
  }
}

variable "environments" {
  default = ["dev", "test", "prod"]
}

resource "random_pet" "server" {
  for_each = toset(var.environments)
  prefix   = each.key
}

output "names" {
  value = { for k, v in random_pet.server : k => v.id }
}