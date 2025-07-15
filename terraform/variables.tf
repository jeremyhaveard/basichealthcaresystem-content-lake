variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "aicontentlake"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "location" {
  description = "Azure region for resources"
  type        = string
  default     = "East US"
}

variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
  default     = "rg-aicontentlake-dev"
}

variable "storage_account_name" {
  description = "Name of the storage account (must be globally unique)"
  type        = string
  default     = "staicontentlakedev001"
}

variable "data_lake_filesystem_name" {
  description = "Name of the data lake filesystem"
  type        = string
  default     = "datalake"
}

variable "key_vault_name" {
  description = "Name of the key vault (must be globally unique)"
  type        = string
  default     = "kv-aicontentlake-dev-001"
}

variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
  default = {
    project     = "AI Content Lake"
    environment = "dev"
    terraform   = "true"
  }
}
