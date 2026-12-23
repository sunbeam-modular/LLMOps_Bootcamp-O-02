terraform {
  required_providers {
    docker = { source = "kreuzwerker/docker", version = "~> 3.0" }
  }
}
provider "docker" {}

variable "host_port" { default = 8081 }

resource "docker_image" "nginx" {
  name          = "nginx:1.27-alpine"
  keep_locally = true
}
resource "docker_container" "web" {
  name  = "tf-nginx"
  image = docker_image.nginx.image_id 
  
  memory    = 128          # MB
  nano_cpus = 250000000    # 0.25 CPU

  ports {
    internal = 80
    external = var.host_port
  }
}
output "url" { value = "http://localhost:${var.host_port}" }

# terraform init
# terraform fmt
# terraform validate
# terraform plan
# terraform apply            # type 'yes'

# Open the URL from the output
# terraform output url
# curl http://localhost:8081

# Show the dependency graph (Slide 16)
# terraform graph            # paste into Graphviz / dreampuf.github.io/GraphvizOnline

# Change the port at runtime (Slide 15: variable precedence)
# terraform apply -var "host_port=9090"
# curl http://localhost:9090

# Tear down
# terraform destroy