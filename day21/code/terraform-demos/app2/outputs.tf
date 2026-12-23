# get the output from terraform
output "file_path" {
  value = local_file.note.filename
}

