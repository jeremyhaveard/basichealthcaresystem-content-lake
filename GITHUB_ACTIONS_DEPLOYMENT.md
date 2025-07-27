# 🏥 Basic Healthcare System - Deployment Guide with GitHub Actions & Terraform

## Overview

This document provides a complete guide for deploying the Basic Healthcare System using GitHub Actions for CI/CD and Terraform with remote state management in Azure.

## 📋 Prerequisites

### Required Software
- **Azure CLI** (v2.0 or later)
- **Terraform** (v1.5.0 or later)
- **Git** (for repository management)
- **GitHub Account** with repository access

### Azure Requirements
- **Azure Subscription** with appropriate permissions
- **Service Principal** for GitHub Actions with:
  - Contributor role on the subscription
  - User Access Administrator role (for RBAC assignments)
- **Azure AD Tenant** access

## 🚀 Initial Setup

### 1. Create Azure Service Principal for GitHub Actions

```bash
# Login to Azure
az login

# Create service principal for GitHub Actions
az ad sp create-for-rbac \
  --name "sp-basic-healthcare-github-actions" \
  --role contributor \
  --scopes /subscriptions/YOUR_SUBSCRIPTION_ID \
  --sdk-auth

# Save the output JSON - you'll need it for GitHub secrets
```

### 2. Setup Terraform Remote State Backend

Run the setup script to create the storage account for Terraform state:

```bash
# Make the script executable
chmod +x scripts/setup-terraform-backend.sh

# Run the setup script
./scripts/setup-terraform-backend.sh
```

This creates:
- Resource Group: `rg-terraform-state-basic-healthcare`
- Storage Account: `stterraformstate001bhc`
- Container: `tfstate`

### 3. Configure GitHub Repository Secrets

Add the following secrets to your GitHub repository (Settings → Secrets and variables → Actions):

#### Required Secrets
```
AZURE_CREDENTIALS
```
Paste the JSON output from the service principal creation.

#### Optional Secrets (for additional configuration)
```
AZURE_SUBSCRIPTION_ID=your-subscription-id
TERRAFORM_STATE_RESOURCE_GROUP=rg-terraform-state-basic-healthcare
TERRAFORM_STATE_STORAGE_ACCOUNT=stterraformstate001bhc
```

## 🏗️ Infrastructure Architecture

### Environments
- **Development** (`dev`): Cost-optimized, basic security
- **Staging** (`staging`): Production-like for testing
- **Production** (`prod`): High availability, enhanced security

### Resources Deployed
- **Resource Group**: Container for all resources
- **Storage Account**: Data Lake Gen2 with hierarchical namespace
- **Key Vault**: Secure credential management with environment-specific policies
- **Cognitive Services**: Computer Vision and Text Analytics
- **Log Analytics Workspace**: Centralized logging
- **Application Insights**: Application monitoring

### Security Features
- **Environment-based Security**: Production has stricter network access
- **Key Vault Integration**: All secrets stored securely
- **Managed Identity Support**: Ready for Azure managed identities
- **Network Security**: Private endpoints in production
- **Backup & Recovery**: Geo-redundant storage in production

## 🔄 CI/CD Pipeline

### Workflow Triggers

#### Automatic Deployments
- **Development**: Triggered on push to `develop` branch
- **Staging**: Triggered on push to `main` branch
- **Production**: Manual trigger only (workflow_dispatch)

#### Pull Request Validation
- Code quality checks
- Terraform validation
- Security scanning
- Terraform plan generation

### Pipeline Stages

1. **Code Quality & Testing**
   - Python syntax validation
   - Code linting (if configured)
   - Security scanning (if configured)

2. **Terraform Validation**
   - Format checking
   - Configuration validation
   - Plan generation for all environments

3. **Environment Deployment**
   - Terraform apply with environment-specific configuration
   - Application configuration
   - Health checks

4. **Notifications**
   - Deployment status summary
   - Links to Azure Portal resources

## 🎯 Deployment Commands

### Local Development (Optional)

```bash
# Initialize Terraform with remote backend
cd terraform
terraform init -backend-config=backend-dev.hcl

# Plan deployment
terraform plan -var-file="environments/dev.tfvars" -out=tfplan

# Apply deployment
terraform apply tfplan

# View outputs
terraform output
```

### GitHub Actions Deployment

#### Development Environment
```bash
# Push to develop branch triggers automatic deployment
git checkout develop
git add .
git commit -m "Deploy to development"
git push origin develop
```

#### Staging Environment
```bash
# Push to main branch triggers staging deployment
git checkout main
git merge develop
git push origin main
```

#### Production Environment
1. Navigate to **Actions** tab in GitHub repository
2. Select **Basic Healthcare System - CI/CD Pipeline**
3. Click **Run workflow**
4. Select:
   - Environment: `prod`
   - Action: `apply`
5. Click **Run workflow**

## 🛠️ Manual Operations

### Viewing Deployed Resources
```bash
# List resource groups
az group list --query "[?contains(name, 'basic-healthcare')]" --output table

# View specific resource group
az resource list --resource-group rg-basic-healthcare-dev --output table
```

### Accessing Key Vault Secrets
```bash
# List secrets in Key Vault
az keyvault secret list --vault-name kv-basichealth-dev --output table

# Get specific secret
az keyvault secret show --vault-name kv-basichealth-dev --name storage-connection-string
```

### Monitoring and Logs
```bash
# View Log Analytics workspace
az monitor log-analytics workspace list --resource-group rg-basic-healthcare-dev

# Query Application Insights
az monitor app-insights query \
  --app basic-healthcare-insights-dev \
  --analytics-query "requests | limit 10"
```

## 🔧 Configuration Management

### Environment-Specific Variables

Each environment uses its own `.tfvars` file:
- `terraform/environments/dev.tfvars`
- `terraform/environments/staging.tfvars`
- `terraform/environments/prod.tfvars`

### Customizing Deployments

To modify configurations:

1. **Update Environment Variables**: Edit the appropriate `.tfvars` file
2. **Modify Infrastructure**: Update `terraform/modules/healthcare-platform/main.tf`
3. **Adjust Security Settings**: Modify network access rules and Key Vault policies

### Production Considerations

For production deployments:
- Review and update `allowed_ip_ranges` in `prod.tfvars`
- Ensure proper network security groups
- Configure backup policies
- Set up monitoring alerts
- Review cost optimization settings

## 🚨 Troubleshooting

### Common Issues

#### Terraform State Lock
```bash
# If state is locked, unlock it (use with caution)
terraform force-unlock LOCK_ID
```

#### Resource Naming Conflicts
- Storage account names must be globally unique
- Key Vault names must be globally unique
- Update names in environment `.tfvars` files

#### Permission Issues
```bash
# Verify Azure login and permissions
az account show
az role assignment list --assignee YOUR_SERVICE_PRINCIPAL_ID
```

#### GitHub Actions Failures
1. Check **Actions** tab for detailed logs
2. Verify GitHub secrets are correctly configured
3. Ensure service principal has sufficient permissions
4. Check Terraform state backend access

### Emergency Procedures

#### Destroy Environment
```bash
# Development
cd terraform
terraform init -backend-config=backend-dev.hcl
terraform destroy -var-file="environments/dev.tfvars"

# Production (use with extreme caution)
terraform init -backend-config=backend-prod.hcl
terraform destroy -var-file="environments/prod.tfvars"
```

#### Rollback Deployment
1. Identify last known good commit
2. Revert to that commit
3. Push to trigger redeployment
4. Or use GitHub Actions to redeploy specific version

## 📊 Monitoring and Maintenance

### Daily Tasks
- Monitor GitHub Actions workflow status
- Check Azure resource health
- Review Application Insights for errors

### Weekly Tasks
- Review security logs
- Check cost management reports
- Update dependencies if needed

### Monthly Tasks
- Review and rotate access keys
- Update Terraform providers
- Perform disaster recovery testing

## 🔗 Quick Links

- [Azure Portal](https://portal.azure.com)
- [GitHub Actions](https://github.com/YOUR_ORG/YOUR_REPO/actions)
- [Terraform Documentation](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [Azure CLI Reference](https://docs.microsoft.com/en-us/cli/azure/)

## 📞 Support

For issues:
1. Check this documentation
2. Review GitHub Actions logs
3. Check Azure service health
4. Contact your Azure support team
