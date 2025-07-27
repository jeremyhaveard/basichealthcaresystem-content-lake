#!/bin/bash

# Setup Terraform Remote State Backend for Basic Healthcare System
# This script creates the Azure Storage Account to store Terraform state files

set -e

echo "🔧 Setting up Terraform remote state backend..."

# Configuration
RESOURCE_GROUP_NAME="rg-terraform-state-basic-healthcare"
STORAGE_ACCOUNT_NAME="stterraformstate001bhc"
CONTAINER_NAME="tfstate"
LOCATION="East US"

# Check if logged into Azure
if ! az account show &>/dev/null; then
    echo "❌ Not logged into Azure. Please run 'az login' first."
    exit 1
fi

echo "✅ Azure login confirmed"

# Create resource group for Terraform state
echo "📦 Creating resource group: $RESOURCE_GROUP_NAME"
az group create \
    --name "$RESOURCE_GROUP_NAME" \
    --location "$LOCATION" \
    --tags \
        "purpose=terraform-state" \
        "project=basic-healthcare-system" \
        "environment=shared"

# Create storage account for Terraform state
echo "💾 Creating storage account: $STORAGE_ACCOUNT_NAME"
az storage account create \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --name "$STORAGE_ACCOUNT_NAME" \
    --sku Standard_LRS \
    --encryption-services blob \
    --https-only true \
    --min-tls-version TLS1_2 \
    --allow-blob-public-access false \
    --tags \
        "purpose=terraform-state" \
        "project=basic-healthcare-system" \
        "environment=shared"

# Get storage account key
echo "🔑 Retrieving storage account key..."
ACCOUNT_KEY=$(az storage account keys list \
    --resource-group "$RESOURCE_GROUP_NAME" \
    --account-name "$STORAGE_ACCOUNT_NAME" \
    --query '[0].value' -o tsv)

# Create container for Terraform state
echo "📁 Creating storage container: $CONTAINER_NAME"
az storage container create \
    --name "$CONTAINER_NAME" \
    --account-name "$STORAGE_ACCOUNT_NAME" \
    --account-key "$ACCOUNT_KEY" \
    --public-access off

echo ""
echo "✅ Terraform remote state backend setup completed!"
echo ""
echo "📋 Backend Configuration Details:"
echo "  Resource Group: $RESOURCE_GROUP_NAME"
echo "  Storage Account: $STORAGE_ACCOUNT_NAME"
echo "  Container: $CONTAINER_NAME"
echo "  Location: $LOCATION"
echo ""
echo "🚀 Next Steps:"
echo "  1. Initialize Terraform with remote backend:"
echo "     cd terraform"
echo "     terraform init -backend-config=backend-dev.hcl"
echo ""
echo "  2. For GitHub Actions, add these secrets to your repository:"
echo "     - AZURE_CREDENTIALS (Service Principal JSON)"
echo "     - TERRAFORM_STATE_RESOURCE_GROUP: $RESOURCE_GROUP_NAME"
echo "     - TERRAFORM_STATE_STORAGE_ACCOUNT: $STORAGE_ACCOUNT_NAME"
echo ""
