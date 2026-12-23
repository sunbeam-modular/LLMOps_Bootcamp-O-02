variable "site_name" {
  type        = string
  description = "use to set the container"
  default     = "mywebsite"
}

variable "host_port" {
  type    = number
  default = 8081
}

locals {
  container_name = "${var.site_name}:web"
}

output "url" {
  value = "http://localhost:${var.host_port}"
}

output "container_name" {
  value = "container name is ${local.container_name}"
}
