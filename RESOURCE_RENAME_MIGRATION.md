# 🔄 Azure Resource Name Migration Guide

## Overview
All Azure resource names have been updated to start with "basic-healthcare" to better reflect the healthcare focus of the platform.

## 📋 Resource Name Changes

### Storage Account
- **Before**: `staicontentdev20250710`
- **After**: `stbasichealthdev20250716`

### Resource Group
- **Before**: `rg-aicontentlake-dev`
- **After**: `rg-basic-healthcare-dev`

### Key Vault
- **Before**: `kv-aicontentdev-20250710`
- **After**: `kv-basichealthdev-20250716`

### Cognitive Services
- **Before**: 
  - `aicontentlake-cv-dev` (Computer Vision)
  - `aicontentlake-ta-dev` (Text Analytics)
- **After**: 
  - `basic-healthcare-cv-dev` (Computer Vision)
  - `basic-healthcare-ta-dev` (Text Analytics)

### Log Analytics
- **Before**: `aicontentlake-logs-dev`
- **After**: `basic-healthcare-logs-dev`

## 🚀 Migration Steps

### 1. Deploy New Resources
```bash
# Navigate to terraform directory
cd terraform

# Initialize and plan with new names
terraform init
terraform plan -var-file="environments/dev.tfvars"

# Deploy new infrastructure
terraform apply -var-file="environments/dev.tfvars"
```

### 2. Data Migration (if needed)
If you have existing data in the old storage account, you can migrate it:

```bash
# Install AzCopy if not already installed
curl -L https://aka.ms/downloadazcopy-v10-mac | tar -xz

# Copy data from old to new storage account
./azcopy copy \
  "https://staicontentdev20250710.blob.core.windows.net/" \
  "https://stbasichealthdev20250716.blob.core.windows.net/" \
  --recursive
```

### 3. Update Application Configuration
The following files have been automatically updated:
- ✅ `terraform/variables.tf`
- ✅ `terraform/environments/dev.tfvars`
- ✅ `terraform/environments/prod.tfvars`
- ✅ `src/web/app.py`
- ✅ `test_platform.py`
- ✅ `test_upload.py`
- ✅ `WEB_UI_GUIDE.md`
- ✅ `docs/OPERATIONS.md`

### 4. Test Platform Connectivity
```bash
# Test the updated platform configuration
cd /Users/jeremy.haveard/Code/basichealthcaresystem-ai-agents
python test_platform.py
```

### 5. Update Environment Variables
If you're using environment variables for configuration, update them:

```bash
export STORAGE_ACCOUNT_NAME="stbasichealthdev20250716"
export RESOURCE_GROUP_NAME="rg-basic-healthcare-dev"
export KEY_VAULT_NAME="kv-basichealthdev-20250716"
```

## 🧪 Testing After Migration

### Test Platform Connectivity
```bash
python test_platform.py
```

### Test File Upload
```bash
python test_upload.py
```

## 🔐 Security Considerations

### Azure RBAC Permissions
You'll need to update any role assignments that reference the old resource names:

```bash
# Remove old permissions (replace with actual subscription ID)
az role assignment delete \
  --assignee "your-user@domain.com" \
  --role "Storage Blob Data Contributor" \
  --scope "/subscriptions/YOUR_SUBSCRIPTION_ID/resourceGroups/rg-aicontentlake-dev/providers/Microsoft.Storage/storageAccounts/staicontentdev20250710"

# Add new permissions
az role assignment create \
  --assignee "your-user@domain.com" \
  --role "Storage Blob Data Contributor" \
  --scope "/subscriptions/YOUR_SUBSCRIPTION_ID/resourceGroups/rg-basic-healthcare-dev/providers/Microsoft.Storage/storageAccounts/stbasichealthdev20250716"
```

### Service Principal Updates
If using service principals, update their permissions and configuration.

## 🗑️ Cleanup Old Resources

⚠️ **Only after confirming the new setup works correctly:**

```bash
# List old resources for review
az resource list --resource-group rg-aicontentlake-dev

# Delete old resource group (this will delete ALL resources in it)
az group delete --name rg-aicontentlake-dev --yes --no-wait
```

## 📊 Production Environment

For production, use the updated `prod.tfvars`:
```bash
terraform apply -var-file="environments/prod.tfvars"
```

Production resource names will follow the same pattern:
- Storage: `stbasichealthprod001`
- Resource Group: `rg-basic-healthcare-prod`
- Key Vault: `kv-basichealthprod-001`

## 🎯 Benefits of New Naming

1. **✅ Healthcare Focus**: Names clearly indicate this is a healthcare platform
2. **✅ Consistency**: All resources follow the same naming convention
3. **✅ Clarity**: "basic-healthcare" is more descriptive than "aicontentlake"
4. **✅ Compliance**: Better alignment with healthcare industry standards
5. **✅ Scalability**: Naming convention supports multiple environments and services

## 📞 Support

If you encounter any issues during migration:
1. Check the logs in the terminal output
2. Verify Azure permissions are correctly set
3. Ensure all configuration files are updated
4. Test each component individually

The platform now uses healthcare-focused naming that better reflects its purpose in the healthcare industry! 🏥✨
