terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "4.7.0"
    }
  }

  # enable the remote state using AWS S3 bucket
  backend "s3" {
    bucket       = "my-llmops-tfstate"
    key          = "llmops/demo/remote/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "docker" {
  # Configuration options
}

resource "docker_container" "web" {
  name  = "web"
  image = "nginx:alpine"
  ports {
    internal = 80
    external = 8001
  }
}

import {
	to = docker_container.web

	# note: copy the full id of the container you want to import 
	id = "ffd216d1f32f0c09f5face5d94124e80165fbf73b247173097c03b94826abdd2"
}
