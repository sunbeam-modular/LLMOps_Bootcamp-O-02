terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "4.7.0"
    }
  }
}

provider "docker" {
  # Configuration options
}

resource "docker_image" "nginx" {
	name = "nginx:alpine"
	keep_locally = true
}

resource "docker_container" "container" {
	name = "site-${var.name}"
	image = docker_image.nginx.image_id
	ports {
		internal = 80
		external = var.port
	}
}
