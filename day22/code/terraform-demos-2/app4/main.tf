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

# declare a variale for setting the type of environment
variable "env" {
  type    = string
  default = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.env)
    error_message = "invalid environment name"
  }
}

# read the contents of a file using data block
data "local_file" "banner" {
  filename = "${path.module}/banner.txt"
}


resource "docker_image" "nginx" {
  name         = "nginx:alpine"
  keep_locally = true
}

resource "docker_container" "web" {
  name  = "${var.env}-web"
  image = docker_image.nginx.image_id
  env   = ["BANNER=${data.local_file.banner.content}"]
  ports {
    internal = 80
    external = 8001
  }
}

output "banner_contents" {
  value = data.local_file.banner.content
}











