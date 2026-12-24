
# use the module web_site to create a site
module "shop" {
  # source of the module
  source = "./modules/web_site"

	# set the values to the variables
  name   = "shop"
  port   = 8081
}

module "blog" {
  source = "./modules/web_site"

	# set the values to the variables
  name   = "blog"
  port   = 8082
}


output "urls" {
  value = [module.shop.url, module.blog.url]
}
