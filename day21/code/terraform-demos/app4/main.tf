terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "4.7.0"
    }
  }
}

provider "docker" {}


variable "host_port" { default = 8081 }

resource "docker_image" "nginx" {
  name         = "nginx:alpine"
  keep_locally = true
}

resource "docker_container" "web" {
  name  = "website"
  image = docker_image.nginx.image_id

  ports {
    internal = 80
    external = var.host_port
  }
}

output "url" {
  value = "http://localhost:${var.host_port}"
}
