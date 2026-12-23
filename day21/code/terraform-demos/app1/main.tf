# terraform block: contains the metadata of the code
terraform {
  required_version = ">= 1.10"
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "3.9.1"
    }

    local = {
      source  = "hashicorp/local"
      version = "2.9.1"
    }
  }
}

# get a random pet name
resource "random_pet" "name" {}

# create a new local file
resource "local_file" "note" {
  filename = "${path.module}/note.txt"
  content  = "Hello, this is my pet named ${random_pet.name.id}"
}

# create a new local file
resource "local_file" "note2" {
  filename = "${path.module}/note2.txt"
  content  = "Hello, this is my pet named ${random_pet.name.id}"
}



# get the output from terraform
output "file_path" {
  value = local_file.note.filename
}

