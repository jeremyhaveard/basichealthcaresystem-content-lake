# Production environment configuration
project_name        = "basic-healthcare"
environment         = "prod"
location            = "East US"
resource_group_name = "rg-basic-healthcare-prod"

# Generate unique names with random suffix for global resources
storage_account_name = "stbasichealthprod001"
key_vault_name       = "kv-basichealth-prod"

data_lake_filesystem_name = "datalake"

# Production security: IP ranges (currently allowing all for POC)
# Add your organization's IP ranges here when moving to production
# allowed_ip_ranges = [
#   "203.0.113.0/24",  # Example: Office network
#   "198.51.100.0/24"  # Example: VPN network  
# ]

tags = {
  project     = "Basic Healthcare AI Platform"
  environment = "prod"
  terraform   = "true"
  owner       = "production-team"
}