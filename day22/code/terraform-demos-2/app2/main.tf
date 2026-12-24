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

# define local variable
locals {
  sites = { shop = 8081, blog = 8082, docs = 8083 }
}

resource "docker_image" "nginx" {
  name         = "nginx:alpine"
  keep_locally = true
}

resource "docker_container" "web" {
  # run a for loop for site variable
  for_each = local.sites

  # rest of the lines will be executed count times
  name  = "web-${each.key}"
  image = docker_image.nginx.image_id

  ports {
    internal = 80

    # from each key-value pair, extract the value
    # shop: 8081, blog: 8082, docs: 8083
    external = each.value
  }
}

output "urls" {
  # this line will produce 3 urls for each of the environments
  value = { for key, port in local.sites : key => "http://localhost:${port}" }
}












