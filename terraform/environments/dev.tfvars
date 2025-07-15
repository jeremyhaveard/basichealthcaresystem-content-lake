# Development environment configuration
project_name         = "aicontentlake"
environment         = "dev"
location            = "East US"
resource_group_name = "rg-aicontentlake-dev"

# Generate unique names with random suffix for global resources
storage_account_name = "staicontentdev20250710"
key_vault_name      = "kv-aicontentdev-20250710"

data_lake_filesystem_name = "datalake"

tags = {
  project     = "AI Content Lake"
  environment = "dev"
  terraform   = "true"
  owner       = "development-team"
}
