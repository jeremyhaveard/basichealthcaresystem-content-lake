# 🚀 Basic Healthcare System - Production POC Deployment

## ✅ Configuration Status: PRODUCTION-ONLY READY

Your configuration has been simplified for production-only deployment as a POC. This streamlined approach focuses on a single, robust production environment.

## 📋 Pre-Deployment Checklist

### 1. 🔐 Azure Service Principal Setup (Required)

**Status**: ⚠️ Needs Setup

Create an Azure Service Principal for GitHub Actions:

```bash
# Login to Azure
az login

# Get your subscription ID
SUBSCRIPTION_ID=$(az account show --query id --output tsv)

# Create service principal
az ad sp create-for-rbac \
  --name "sp-basic-healthcare-github-actions" \
  --role contributor \
  --scopes /subscriptions/$SUBSCRIPTION_ID \
  --sdk-auth
```

**Copy the entire JSON output** - you'll need it for GitHub secrets.

### 2. 🏗️ Terraform Backend Setup (Required)

**Status**: ⚠️ Needs Setup

Create the Terraform state storage:

```bash
# Make sure you're logged into Azure
az login

# Run the setup script
chmod +x scripts/setup-terraform-backend.sh
./scripts/setup-terraform-backend.sh
```

### 3. 🌐 GitHub Repository Secrets (Required)

Add this secret to your GitHub repository:

| Secret Name | Description | Status |
|------------|-------------|--------|
| `AZURE_CREDENTIALS` | Service Principal JSON from step 1 | ⚠️ Required |

**How to add secrets:**
1. Go to your GitHub repository
2. Settings → Secrets and variables → Actions
3. Click "New repository secret"
4. Name: `AZURE_CREDENTIALS`
5. Value: Paste the JSON from step 1

### 4. 🛡️ Production Security (Recommended)

Update your IP ranges in `terraform/environments/prod.tfvars`:

```hcl
allowed_ip_ranges = [
  "YOUR.OFFICE.IP.RANGE/24",
  "YOUR.VPN.IP.RANGE/24"
]
```

## 🚀 Simplified Deployment Process

### Automatic Deployment
- **Push to `main` branch**: Automatically deploys to production
- **Manual workflow**: Use GitHub Actions "Run workflow" for plan/apply/destroy

### Manual Deployment
```bash
cd terraform
terraform init -backend-config=backend-prod.hcl
terraform plan -var-file="environments/prod.tfvars"
terraform apply
```

## 🏥 What Gets Deployed

Your production environment includes:

### Core Infrastructure
- **Resource Group**: `rg-basic-healthcare-prod`
- **Data Lake Storage**: `stbasichealthprod001` (ADLS Gen2)
- **Key Vault**: `kv-basichealth-prod` (secure secrets)

### AI/ML Services
- **Computer Vision API**: Document and image analysis
- **Text Analytics API**: NLP and text processing

### Monitoring & Security
- **Application Insights**: Performance monitoring
- **Log Analytics**: Centralized logging
- **Network Security**: IP restrictions, HTTPS-only
- **Compliance**: 90-day log retention, GRS storage

## 🔄 Simplified Workflow

1. **Code Changes**: Push to `main` branch
2. **Validation**: Automatic syntax and security checks
3. **Planning**: Terraform plan generated and reviewed
4. **Deployment**: Automatic deployment to production
5. **Health Check**: Verify resources and connectivity

## 📊 Quick Commands

```bash
# Validate configuration
bash scripts/validate-configuration.sh

# Manual Terraform operations
cd terraform
terraform init -backend-config=backend-prod.hcl
terraform plan -var-file="environments/prod.tfvars"
terraform apply

# Check deployment status
az group show --name rg-basic-healthcare-prod
```

## 🎯 Ready for POC Deployment!

This simplified configuration is perfect for:
- ✅ **Proof of Concept** development
- ✅ **Single environment** focus
- ✅ **Production-grade** security and monitoring
- ✅ **Easy scaling** to multi-environment later

Complete the checklist above, then push to `main` branch or use "Run workflow" in GitHub Actions.

---

🏥 **Basic Healthcare System POC** - Simplified for rapid deployment
