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

variable "enable_monitoring" {
  type    = bool
  default = true
}

variable "env" {
  type    = string
  default = "dev"
}

resource "docker_image" "nginx" {
  name         = "nginx"
  keep_locally = true
}

resource "docker_container" "web" {
  # if the moniotoring flag is true, only then create a container for this image
  count = var.enable_monitoring ? 1 : 0
	#count = 3

  name  = "${var.env}-monitor"
	#name = "${count.index}-monitor"
  image = docker_image.nginx.image_id
  ports {
    internal = 80
    external = 8001
  }
}


output "chosen_image" {
  value = var.env == "prod" ? "nginx:1.17" : "nginx:latest"
}
