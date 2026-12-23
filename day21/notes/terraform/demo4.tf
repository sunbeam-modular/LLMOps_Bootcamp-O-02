variable "environment" {
  type    = string
  default = "development"
  validation {
    condition     = contains(["development", "staging", "production"], var.environment)
    error_message = "Environment must be development, staging, or production."
  }
}

variable "app_name" {
  type    = string
  default = "demo-app"
}

locals {
  config_content = <<-EOT
    Environment: ${var.environment}
    Application: ${var.app_name}
  EOT
}

resource "local_file" "config" {
  filename = "${path.module}/generated/${var.environment}-config.txt"
  content  = local.config_content
}

output "generated_file" {
  value = local_file.config.filename
}