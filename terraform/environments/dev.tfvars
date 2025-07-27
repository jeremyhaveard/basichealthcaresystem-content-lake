# Development environment configuration
project_name        = "basic-healthcare"
environment         = "dev"
location            = "East US"
resource_group_name = "rg-basic-healthcare-dev"

# Generate unique names with random suffix for global resources
storage_account_name = "stbasichealthdev20250716"
key_vault_name       = "kv-basichealth-dev"

data_lake_filesystem_name = "datalake"

tags = {
  project     = "Basic Healthcare AI Platform"
  environment = "dev"
  terraform   = "true"
  owner       = "development-team"
}
