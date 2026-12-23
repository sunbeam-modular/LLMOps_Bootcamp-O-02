terraform {
  required_version = ">= 1.6"
  required_providers {
    random = { source = "hashicorp/random", version = "~> 3.6" }
    local  = { source = "hashicorp/local",  version = "~> 2.5" }
  }
}

resource "random_pet" "name" {}

resource "local_file" "note" {
  filename = "${path.module}/note.txt"
  content  = "Hello, I am ${random_pet.name.id}"
}

output "file_path" { value = local_file.note.filename }

# 1. Download providers (run once)
# terraform init

# 2. Format + validate (fast, teach the habit)
# terraform fmt
# terraform validate

# 3. Preview changes — nothing is created
# terraform plan

# 4. Apply
# terraform apply          # type 'yes'

# 5. Inspect results
# cat note.txt
# terraform output
# terraform show
# terraform state list

# 6. Prove idempotency (key teaching moment)
# terraform plan           # should say: No changes. Your infrastructure matches the configuration.

# 7. Change content in main.tf, then re-plan
# terraform plan           # shows "~ update in place"

# 8. Save a plan and apply exactly that plan (good pipeline habit)
# terraform plan -out=tfplan
# terraform apply tfplan

# 9. Destroy everything
# terraform destroy        # type 'yes'
# ls                       # note.txt is gone