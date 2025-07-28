#!/bin/bash

# Test Terraform Authentication Setup
# This script helps verify that Terraform can authenticate with Azure

echo "🔍 Testing Terraform Azure Authentication"
echo "========================================"

# Check if we're in the correct directory
if [ ! -f "main.tf" ]; then
    echo "❌ Error: Please run this script from the terraform directory"
    exit 1
fi

echo ""
echo "🔐 Checking Azure Authentication Methods..."

# Method 1: Azure CLI
echo "1. Testing Azure CLI authentication:"
if az account show &>/dev/null; then
    echo "   ✅ Azure CLI is logged in"
    SUBSCRIPTION_ID=$(az account show --query id --output tsv)
    echo "   📋 Subscription: $SUBSCRIPTION_ID"
else
    echo "   ❌ Azure CLI not logged in"
fi

echo ""

# Method 2: Service Principal Environment Variables
echo "2. Checking Service Principal environment variables:"
if [ -n "$ARM_CLIENT_ID" ] && [ -n "$ARM_CLIENT_SECRET" ] && [ -n "$ARM_SUBSCRIPTION_ID" ] && [ -n "$ARM_TENANT_ID" ]; then
    echo "   ✅ Service Principal environment variables are set"
    echo "   📋 Client ID: $ARM_CLIENT_ID"
    echo "   📋 Subscription ID: $ARM_SUBSCRIPTION_ID"
    echo "   📋 Tenant ID: $ARM_TENANT_ID"
    echo "   🔒 Client Secret: [HIDDEN]"
else
    echo "   ❌ Service Principal environment variables not set"
    echo "   💡 To set them manually:"
    echo "      export ARM_CLIENT_ID='your-client-id'"
    echo "      export ARM_CLIENT_SECRET='your-client-secret'"
    echo "      export ARM_SUBSCRIPTION_ID='your-subscription-id'"
    echo "      export ARM_TENANT_ID='your-tenant-id'"
fi

echo ""

# Test Terraform initialization
echo "🚀 Testing Terraform initialization..."
if terraform init -backend-config=backend-prod.hcl -no-color; then
    echo "✅ Terraform initialization successful!"
    
    echo ""
    echo "📋 Testing Terraform plan..."
    if terraform plan -var-file="environments/prod.tfvars" -no-color; then
        echo "✅ Terraform plan successful!"
    else
        echo "❌ Terraform plan failed"
        echo "💡 This might be due to:"
        echo "   - Authentication issues"
        echo "   - Missing backend storage account"
        echo "   - Incorrect configuration"
    fi
else
    echo "❌ Terraform initialization failed"
    echo "💡 Common issues:"
    echo "   - Backend storage account doesn't exist (run: ./scripts/setup-terraform-backend.sh)"
    echo "   - Authentication not properly configured"
    echo "   - Network connectivity issues"
fi

echo ""
echo "🏥 Basic Healthcare System - Authentication Test Complete"
