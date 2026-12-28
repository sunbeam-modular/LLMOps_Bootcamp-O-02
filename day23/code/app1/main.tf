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

resource "docker_container" "db" {
	name = "db"
	image = "nginx:alpine"

	ports {
		internal = 80
		external = 8002
	}	
}
resource "docker_container" "web" {
	name = "nginx"
	image = "nginx:alpine"

	# note: chosen to demonstrate how not to store the secrets in tf files
	env = ["DB_PASSWORD=test1234"]

	ports {
		internal = 80
		external = 8001
	}	
}
