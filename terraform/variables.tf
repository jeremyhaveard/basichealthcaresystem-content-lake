variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "basic-healthcare"
  validation {
    condition     = length(var.project_name) > 0 && length(var.project_name) <= 20
    error_message = "Project name must be between 1 and 20 characters."
  }
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be one of: dev, staging, prod."
  }
}

variable "location" {
  description = "Azure region for resources"
  type        = string
  default     = "East US"
}

variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
  default     = "rg-basic-healthcare-dev"
}

variable "storage_account_name" {
  description = "Name of the storage account (must be globally unique)"
  type        = string
  default     = "stbasichealthcaredev001"
  validation {
    condition     = length(var.storage_account_name) >= 3 && length(var.storage_account_name) <= 24
    error_message = "Storage account name must be between 3 and 24 characters."
  }
}

variable "data_lake_filesystem_name" {
  description = "Name of the data lake filesystem"
  type        = string
  default     = "datalake"
}

variable "key_vault_name" {
  description = "Name of the key vault (must be globally unique)"
  type        = string
  default     = "kv-basichealth-dev"
  validation {
    condition     = length(var.key_vault_name) >= 3 && length(var.key_vault_name) <= 24
    error_message = "Key vault name must be between 3 and 24 characters."
  }
}

variable "allowed_ip_ranges" {
  description = "List of IP ranges allowed to access resources in production"
  type        = list(string)
  default     = []
}

variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
  default = {
    project     = "Basic Healthcare AI Platform"
    environment = "dev"
    terraform   = "true"
  }
}
