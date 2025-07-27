# Production environment configuration
project_name        = "basic-healthcare"
environment         = "prod"
location            = "East US"
resource_group_name = "rg-basic-healthcare-prod"

# Generate unique names with random suffix for global resources
storage_account_name = "stbasichealthprod001"
key_vault_name       = "kv-basichealthprod-001"

data_lake_filesystem_name = "datalake"

tags = {
  project     = "Basic Healthcare AI Platform"
  environment = "prod"
  terraform   = "true"
  owner       = "production-team"
}