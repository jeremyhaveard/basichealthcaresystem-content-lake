# Azure AI Content Lake Infrastructure
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~>3.0"
    }
  }

  # Remote backend configuration for state management
  backend "azurerm" {
    # Backend configuration will be provided via backend config files
    # or command line parameters during terraform init
  }
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy    = var.environment != "prod"
      recover_soft_deleted_key_vaults = true
    }
    storage {
      # Note: prevent_deletion_if_contains_resources is not available in this provider version
      # This would be useful for production environments
    }
  }
}

# Deploy the healthcare platform using the module
module "healthcare_platform" {
  source = "./modules/healthcare-platform"

  # Required variables
  project_name              = var.project_name
  environment               = var.environment
  location                  = var.location
  resource_group_name       = var.resource_group_name
  storage_account_name      = var.storage_account_name
  key_vault_name            = var.key_vault_name
  data_lake_filesystem_name = var.data_lake_filesystem_name

  # Optional variables
  allowed_ip_ranges = var.allowed_ip_ranges
  tags              = var.tags
}
