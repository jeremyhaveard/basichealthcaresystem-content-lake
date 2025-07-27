# 🔐 GitHub Actions Azure Service Principal Setup Guide

## Overview
This guide helps you create an Azure Service Principal for GitHub Actions and configure the necessary secrets for automated deployment.

## Step 1: Create Azure Service Principal

### Method 1: Using Azure CLI (Recommended)

```bash
# Login to Azure
az login

# Get your subscription ID
az account show --query id --output tsv

# Create service principal with contributor access
az ad sp create-for-rbac \
  --name "sp-basic-healthcare-github-actions" \
  --role contributor \
  --scopes /subscriptions/YOUR_SUBSCRIPTION_ID \
  --sdk-auth
```

**Important**: Save the entire JSON output - you'll need it for GitHub secrets!

The output should look like this:
```json
{
  "clientId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "clientSecret": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "subscriptionId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "tenantId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "activeDirectoryEndpointUrl": "https://login.microsoftonline.com",
  "resourceManagerEndpointUrl": "https://management.azure.com/",
  "activeDirectoryGraphResourceId": "https://graph.windows.net/",
  "sqlManagementEndpointUrl": "https://management.core.windows.net:8443/",
  "galleryEndpointUrl": "https://gallery.azure.com/",
  "managementEndpointUrl": "https://management.core.windows.net/"
}
```

### Method 2: Using Azure Portal

1. Navigate to **Azure Active Directory** → **App registrations**
2. Click **New registration**
3. Name: `sp-basic-healthcare-github-actions`
4. Click **Register**
5. Go to **Certificates & secrets** → **Client secrets** → **New client secret**
6. Copy the secret value immediately (it won't be shown again)
7. Go to **Subscriptions** → Select your subscription → **Access control (IAM)**
8. Click **Add role assignment**
9. Role: **Contributor**
10. Assign access to: **User, group, or service principal**
11. Select your service principal

## Step 2: Configure GitHub Repository Secrets

### Navigate to GitHub Repository Settings
1. Go to your GitHub repository
2. Click **Settings** (top menu)
3. Click **Secrets and variables** → **Actions** (left sidebar)
4. Click **New repository secret**

### Required Secrets

#### 1. AZURE_CREDENTIALS
- **Name**: `AZURE_CREDENTIALS`
- **Value**: The complete JSON output from the service principal creation
```json
{
  "clientId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "clientSecret": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "subscriptionId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "tenantId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "activeDirectoryEndpointUrl": "https://login.microsoftonline.com",
  "resourceManagerEndpointUrl": "https://management.azure.com/",
  "activeDirectoryGraphResourceId": "https://graph.windows.net/",
  "sqlManagementEndpointUrl": "https://management.core.windows.net:8443/",
  "galleryEndpointUrl": "https://gallery.azure.com/",
  "managementEndpointUrl": "https://management.core.windows.net/"
}
```

#### 2. AZURE_SUBSCRIPTION_ID (Optional but recommended)
- **Name**: `AZURE_SUBSCRIPTION_ID`
- **Value**: Your Azure subscription ID (from the JSON above)

## Step 3: Test Service Principal Access

```bash
# Test the service principal login
az login --service-principal \
  --username CLIENT_ID \
  --password CLIENT_SECRET \
  --tenant TENANT_ID

# Verify access
az account show
az group list
```

## Step 4: Verify GitHub Actions Configuration

The GitHub Actions workflow (`.github/workflows/ci-cd.yml`) uses these secrets in the **Azure Login** step:

```yaml
- name: Azure Login
  uses: azure/login@v1
  with:
    creds: ${{ secrets.AZURE_CREDENTIALS }}
```

## Security Best Practices

### Service Principal Permissions
- ✅ **Principle of Least Privilege**: Only grant necessary permissions
- ✅ **Scope Limitation**: Limit to specific resource groups if possible
- ✅ **Regular Rotation**: Rotate client secrets regularly
- ✅ **Monitor Usage**: Enable audit logging for the service principal

### Secret Management
- ✅ **Never commit secrets**: Use GitHub secrets, never commit to code
- ✅ **Environment-specific secrets**: Use different service principals for different environments
- ✅ **Access monitoring**: Monitor who has access to repository secrets

### Additional Security Options

#### Option 1: Limit Service Principal to Resource Groups
```bash
# Create service principal with resource group scope
az ad sp create-for-rbac \
  --name "sp-basic-healthcare-dev" \
  --role contributor \
  --scopes /subscriptions/YOUR_SUBSCRIPTION_ID/resourceGroups/rg-basic-healthcare-dev \
  --sdk-auth
```

#### Option 2: Use Managed Identity (Advanced)
For enhanced security, consider using Azure Managed Identity with self-hosted GitHub runners.

## Troubleshooting

### Common Issues

#### 1. "Insufficient privileges" Error
```bash
# Check current role assignments
az role assignment list --assignee SERVICE_PRINCIPAL_CLIENT_ID

# Add User Access Administrator role if needed (for RBAC operations)
az role assignment create \
  --assignee SERVICE_PRINCIPAL_CLIENT_ID \
  --role "User Access Administrator" \
  --scope /subscriptions/YOUR_SUBSCRIPTION_ID
```

#### 2. "Resource provider not registered" Error
```bash
# Register required providers
az provider register --namespace Microsoft.Storage
az provider register --namespace Microsoft.KeyVault
az provider register --namespace Microsoft.CognitiveServices
az provider register --namespace Microsoft.Insights
az provider register --namespace Microsoft.OperationalInsights
```

#### 3. "Authentication failed" Error
- Verify the JSON format in AZURE_CREDENTIALS secret
- Ensure no extra spaces or characters
- Check that client secret hasn't expired

### Validation Commands

```bash
# Test Terraform state backend access
az storage blob list \
  --container-name tfstate \
  --account-name stterraformstate001bhc

# Test resource creation permissions
az group create \
  --name test-permissions \
  --location "East US"

# Clean up test
az group delete \
  --name test-permissions \
  --yes
```

## Next Steps

1. ✅ Service principal created and configured
2. ✅ GitHub secrets added
3. ✅ Terraform backend setup completed
4. 🚀 Ready for deployment via GitHub Actions!

### Trigger Your First Deployment

1. **Development**: Push code to `develop` branch
2. **Staging**: Push code to `main` branch  
3. **Production**: Use GitHub Actions **Run workflow** button

### Monitor Deployments

- **GitHub Actions**: Repository → Actions tab
- **Azure Portal**: Monitor resource creation in real-time
- **Terraform State**: Check state file in Azure Storage

## Support

If you encounter issues:
1. Check GitHub Actions logs for detailed error messages
2. Verify Azure permissions and service principal configuration
3. Ensure Terraform backend storage account is accessible
4. Review Azure resource quotas and limits
