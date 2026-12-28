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

	# note: this block will not let you delete the container
	lifecycle {
		prevent_destroy = true
	}
}
