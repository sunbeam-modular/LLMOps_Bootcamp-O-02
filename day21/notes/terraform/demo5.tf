terraform {
  required_providers {
    docker = { source = "kreuzwerker/docker", version = "~> 3.0" }
  }
}
provider "docker" {}

resource "docker_image" "custom" {
  name = "tf-custom-nginx:latest"

  build {
    context = "."
    tag     = ["tf-custom-nginx:latest"]
  }

  triggers = {
    dockerfile_sha = filesha1("${path.module}/Dockerfile")
  }
}

resource "docker_container" "custom" {
  name  = "tf-custom"
  image = docker_image.custom.image_id

  ports {
    internal = 80
    external = 8083
  }
}

output "url" {
  value = "http://localhost:8083"
}