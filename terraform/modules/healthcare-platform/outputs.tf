# Healthcare Platform Module - Outputs

output "resource_group_name" {
  description = "Name of the resource group"
  value       = azurerm_resource_group.main.name
}

output "resource_group_id" {
  description = "ID of the resource group"
  value       = azurerm_resource_group.main.id
}

output "resource_group_location" {
  description = "Location of the resource group"
  value       = azurerm_resource_group.main.location
}

output "storage_account_name" {
  description = "Name of the storage account"
  value       = azurerm_storage_account.datalake.name
}

output "storage_account_id" {
  description = "ID of the storage account"
  value       = azurerm_storage_account.datalake.id
}

output "data_lake_primary_endpoint" {
  description = "Primary endpoint of the data lake"
  value       = azurerm_storage_account.datalake.primary_dfs_endpoint
}

output "data_lake_filesystem_name" {
  description = "Name of the data lake filesystem"
  value       = azurerm_storage_data_lake_gen2_filesystem.main.name
}

output "key_vault_id" {
  description = "ID of the key vault"
  value       = azurerm_key_vault.main.id
}

output "key_vault_uri" {
  description = "URI of the key vault"
  value       = azurerm_key_vault.main.vault_uri
}

output "cognitive_services_endpoints" {
  description = "Endpoints for cognitive services"
  value = {
    computer_vision = azurerm_cognitive_account.computer_vision.endpoint
    text_analytics  = azurerm_cognitive_account.text_analytics.endpoint
  }
}

output "cognitive_services_ids" {
  description = "IDs for cognitive services"
  value = {
    computer_vision = azurerm_cognitive_account.computer_vision.id
    text_analytics  = azurerm_cognitive_account.text_analytics.id
  }
}

output "log_analytics_workspace_id" {
  description = "ID of the log analytics workspace"
  value       = azurerm_log_analytics_workspace.main.id
}

output "log_analytics_workspace_name" {
  description = "Name of the log analytics workspace"
  value       = azurerm_log_analytics_workspace.main.name
}

output "application_insights_id" {
  description = "ID of the application insights"
  value       = azurerm_application_insights.main.id
}

output "application_insights_instrumentation_key" {
  description = "Instrumentation key for Application Insights"
  value       = azurerm_application_insights.main.instrumentation_key
  sensitive   = true
}

output "application_insights_connection_string" {
  description = "Connection string for Application Insights"
  value       = azurerm_application_insights.main.connection_string
  sensitive   = true
}
