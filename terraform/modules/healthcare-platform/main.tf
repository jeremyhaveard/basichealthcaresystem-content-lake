# Healthcare Platform Module - Main Configuration

terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~>3.0"
    }
  }
}

# Get current client config
data "azurerm_client_config" "current" {}

# Resource Group
resource "azurerm_resource_group" "main" {
  name     = var.resource_group_name
  location = var.location
  tags     = var.tags
}

# Storage Account for Data Lake
resource "azurerm_storage_account" "datalake" {
  name                     = var.storage_account_name
  resource_group_name      = azurerm_resource_group.main.name
  location                 = azurerm_resource_group.main.location
  account_tier             = "Standard"
  account_replication_type = var.environment == "prod" ? "GRS" : "LRS"
  is_hns_enabled           = true # Hierarchical namespace for Data Lake Gen2

  # Security configurations
  https_traffic_only_enabled      = true
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false

  blob_properties {
    delete_retention_policy {
      days = var.environment == "prod" ? 30 : 7
    }
    # Note: versioning_enabled cannot be true when is_hns_enabled (Data Lake Gen2) is true
    # versioning_enabled = var.environment == "prod" ? true : false
  }

  tags = var.tags
}

# Storage Container for Data Lake
resource "azurerm_storage_data_lake_gen2_filesystem" "main" {
  name               = var.data_lake_filesystem_name
  storage_account_id = azurerm_storage_account.datalake.id
}

# Key Vault
resource "azurerm_key_vault" "main" {
  name                = var.key_vault_name
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  tenant_id           = data.azurerm_client_config.current.tenant_id
  sku_name            = "standard"

  # Security configurations
  soft_delete_retention_days = 90
  purge_protection_enabled   = var.environment == "prod" ? true : false

  # Network access
  # Note: For POC, allowing all access to avoid GitHub Actions IP issues
  # In production, configure specific IP ranges in allowed_ip_ranges variable
  network_acls {
    bypass         = "AzureServices"
    default_action = "Allow"  # Temporarily allow all for POC
    ip_rules       = []       # Empty for POC simplicity
  }

  tags = var.tags
}

# Key Vault Access Policy for current user/service principal
resource "azurerm_key_vault_access_policy" "current_user" {
  key_vault_id = azurerm_key_vault.main.id
  tenant_id    = data.azurerm_client_config.current.tenant_id
  object_id    = data.azurerm_client_config.current.object_id

  key_permissions = [
    "Get", "List", "Create", "Update", "Delete", "Backup", "Restore"
  ]

  secret_permissions = [
    "Get", "List", "Set", "Delete", "Backup", "Restore"
  ]

  certificate_permissions = [
    "Get", "List", "Create", "Update", "Delete", "Import"
  ]
}

# Cognitive Services - Computer Vision
resource "azurerm_cognitive_account" "computer_vision" {
  name                = "${var.project_name}-cv-${var.environment}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  kind                = "ComputerVision"
  sku_name            = var.environment == "prod" ? "S1" : "S1"

  # Security configurations
  public_network_access_enabled = var.environment == "prod" ? false : true

  tags = var.tags
}

# Cognitive Services - Text Analytics
resource "azurerm_cognitive_account" "text_analytics" {
  name                = "${var.project_name}-ta-${var.environment}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  kind                = "TextAnalytics"
  sku_name            = var.environment == "prod" ? "S" : "S"

  # Security configurations
  public_network_access_enabled = var.environment == "prod" ? false : true

  tags = var.tags
}

# Log Analytics Workspace
resource "azurerm_log_analytics_workspace" "main" {
  name                = "${var.project_name}-logs-${var.environment}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  sku                 = "PerGB2018"
  retention_in_days   = var.environment == "prod" ? 90 : 30

  tags = var.tags
}

# Application Insights
resource "azurerm_application_insights" "main" {
  name                = "${var.project_name}-insights-${var.environment}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  workspace_id        = azurerm_log_analytics_workspace.main.id
  application_type    = "web"
  retention_in_days   = var.environment == "prod" ? 90 : 30

  tags = var.tags
}

# Store secrets in Key Vault
resource "azurerm_key_vault_secret" "storage_connection_string" {
  depends_on   = [azurerm_key_vault_access_policy.current_user]
  name         = "storage-connection-string"
  value        = azurerm_storage_account.datalake.primary_connection_string
  key_vault_id = azurerm_key_vault.main.id

  tags = var.tags
}

resource "azurerm_key_vault_secret" "computer_vision_key" {
  depends_on   = [azurerm_key_vault_access_policy.current_user]
  name         = "computer-vision-key"
  value        = azurerm_cognitive_account.computer_vision.primary_access_key
  key_vault_id = azurerm_key_vault.main.id

  tags = var.tags
}

resource "azurerm_key_vault_secret" "text_analytics_key" {
  depends_on   = [azurerm_key_vault_access_policy.current_user]
  name         = "text-analytics-key"
  value        = azurerm_cognitive_account.text_analytics.primary_access_key
  key_vault_id = azurerm_key_vault.main.id

  tags = var.tags
}
