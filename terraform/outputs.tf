output "resource_group_name" {
  description = "Name of the resource group"
  value       = module.healthcare_platform.resource_group_name
}

output "resource_group_id" {
  description = "ID of the resource group"
  value       = module.healthcare_platform.resource_group_id
}

output "resource_group_location" {
  description = "Location of the resource group"
  value       = module.healthcare_platform.resource_group_location
}

output "storage_account_name" {
  description = "Name of the storage account"
  value       = module.healthcare_platform.storage_account_name
}

output "storage_account_id" {
  description = "ID of the storage account"
  value       = module.healthcare_platform.storage_account_id
}

output "data_lake_primary_endpoint" {
  description = "Primary endpoint of the data lake"
  value       = module.healthcare_platform.data_lake_primary_endpoint
}

output "data_lake_filesystem_name" {
  description = "Name of the data lake filesystem"
  value       = module.healthcare_platform.data_lake_filesystem_name
}

output "key_vault_id" {
  description = "ID of the key vault"
  value       = module.healthcare_platform.key_vault_id
}

output "key_vault_uri" {
  description = "URI of the key vault"
  value       = module.healthcare_platform.key_vault_uri
}

output "cognitive_services_endpoints" {
  description = "Endpoints for cognitive services"
  value       = module.healthcare_platform.cognitive_services_endpoints
}

output "cognitive_services_ids" {
  description = "IDs for cognitive services"
  value       = module.healthcare_platform.cognitive_services_ids
}

output "log_analytics_workspace_id" {
  description = "ID of the log analytics workspace"
  value       = module.healthcare_platform.log_analytics_workspace_id
}

output "log_analytics_workspace_name" {
  description = "Name of the log analytics workspace"
  value       = module.healthcare_platform.log_analytics_workspace_name
}

output "application_insights_id" {
  description = "ID of the application insights"
  value       = module.healthcare_platform.application_insights_id
}

output "application_insights_instrumentation_key" {
  description = "Instrumentation key for Application Insights"
  value       = module.healthcare_platform.application_insights_instrumentation_key
  sensitive   = true
}

output "application_insights_connection_string" {
  description = "Connection string for Application Insights"
  value       = module.healthcare_platform.application_insights_connection_string
  sensitive   = true
}
