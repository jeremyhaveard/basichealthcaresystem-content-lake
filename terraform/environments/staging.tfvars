# Staging environment configuration
project_name        = "basic-healthcare"
environment         = "staging"
location            = "East US"
resource_group_name = "rg-basic-healthcare-staging"

# Generate unique names with random suffix for global resources
storage_account_name = "stbasichealthstg001"
key_vault_name       = "kv-basichealth-stg"

data_lake_filesystem_name = "datalake"

tags = {
  project     = "Basic Healthcare AI Platform"
  environment = "staging"
  terraform   = "true"
  owner       = "staging-team"
}
