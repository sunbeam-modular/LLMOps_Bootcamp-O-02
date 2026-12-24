terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "4.7.0"
    }
  }
}

provider "docker" {
}

# variable block
variable "env" {
  type = string

  # validate the value stored in the variable
  validation {
    # check if the env variable has the values from the list
    condition = contains(["dev", "staging", "prod"], var.env)

    # if the condition fails
    error_message = "env must be in dev | staging | prod"
  }
}

variable "port" {
  type = number
  validation {
    condition     = var.port > 1024 && var.port < 65536
    error_message = "port number must be between 1025 and 65536"
  }
}

# resource block
resource "docker_image" "nginx" {
  name         = "nginx:alpine"
  keep_locally = true
}


resource "docker_container" "web" {
  name  = "${var.env}-container"
  image = docker_image.nginx.image_id

  ports {
    internal = 80
    external = var.port
  }
}
