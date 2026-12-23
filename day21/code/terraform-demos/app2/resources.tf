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

