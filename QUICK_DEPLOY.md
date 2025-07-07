# Quick Deployment Guide - Azure AI Content Lake Platform

## 🚀 Step-by-Step Deployment

### Step 1: Prerequisites
Run the setup script to install required tools:
```bash
./setup.sh
```

Or install manually:
```bash
# Install Azure CLI (macOS)
brew install azure-cli

# Install Terraform (macOS)  
brew install terraform

# Verify installations
az --version
terraform --version
python3 --version
```

### Step 2: Azure Authentication
```bash
# Login to Azure
az login

# List your subscriptions
az account list --output table

# Set the subscription you want to use
az account set --subscription "Your Subscription Name"

# Verify current subscription
az account show
```

### Step 3: Deploy Infrastructure
```bash
# Navigate to project directory
cd /Users/jeremy.haveard/Code/basichealthcaresystem-ai-agents

# Deploy development environment
python scripts/deploy.py --environment dev
```

The deployment script will:
- ✅ Check prerequisites
- ✅ Verify Azure login
- ✅ Set up Terraform backend
- ✅ Deploy infrastructure with Terraform
- ✅ Configure Python environment
- ✅ Create environment configuration files
- ✅ Run basic tests

### Step 4: Verify Deployment
```bash
# Check deployed resources
az group list --query "[?contains(name, 'ai-content-lake')]" --output table

# Test the application
cd src
source venv/bin/activate
python -c "from config import get_config; print('✅ Configuration loaded successfully')"
```

## 🎯 Environment Options

### Development Environment (Recommended for first deployment)
```bash
python scripts/deploy.py --environment dev
```
- Cost-optimized settings
- Basic SKU services
- Relaxed security (easier testing)
- Shorter retention periods

### Production Environment
```bash
python scripts/deploy.py --environment prod
```
- Production-grade settings
- Premium SKU services
- Full security with private endpoints
- Extended retention periods

## 🔧 Manual Deployment (Alternative)

If you prefer manual control:

### 1. Setup Terraform Backend
```bash
# Create resource group for Terraform state
az group create --name rg-terraform-state --location "East US"

# Create storage account for state
az storage account create \
  --resource-group rg-terraform-state \
  --name tfstateai$(date +%s) \
  --sku Standard_LRS \
  --encryption-services blob

# Create container
az storage container create \
  --name tfstate \
  --account-name tfstateai$(date +%s)
```

### 2. Deploy Infrastructure
```bash
cd terraform

# Initialize Terraform
terraform init

# Plan deployment
terraform plan -var-file="environments/dev.tfvars" -out=tfplan

# Apply deployment
terraform apply tfplan
```

### 3. Setup Application
```bash
cd ../src

# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Get Terraform outputs for configuration
cd ../terraform
terraform output -json > ../src/terraform_outputs.json
```

## 🔍 Post-Deployment Verification

### Check Resource Groups
```bash
az group list --query "[?contains(name, 'ai-content-lake')]" --output table
```

### Test Storage Access
```bash
az storage account list --query "[?contains(name, 'aicontentlake')]" --output table
```

### Test Cognitive Services
```bash
az cognitiveservices account list --query "[?contains(name, 'ai-content-lake')]" --output table
```

### Access Azure Portal
Visit [Azure Portal](https://portal.azure.com) and search for "ai-content-lake" to see your deployed resources.

## 🛠 Troubleshooting

### Common Issues

#### Permission Errors
```bash
# Check current account
az account show

# You need Contributor role on the subscription
az role assignment list --assignee $(az account show --query user.name -o tsv)
```

#### Resource Name Conflicts
Storage account names must be globally unique. The deployment script handles this automatically, but if you see conflicts:
- Wait a few minutes and retry
- Modify the `unique_suffix` in Terraform variables

#### Network Issues
If deployment fails on networking:
```bash
# Check if resource providers are registered
az provider register --namespace Microsoft.Network
az provider register --namespace Microsoft.Storage
az provider register --namespace Microsoft.CognitiveServices
```

### Getting Help
1. Check the deployment logs in the terminal
2. Review `terraform/terraform.tfstate` for current state
3. Use `az activity-log list` to see Azure operation logs
4. Check the full documentation in `docs/DEPLOYMENT.md`

## 📊 Next Steps After Deployment

1. **Explore the Platform**: Access Azure Portal to see your resources
2. **Test Data Ingestion**: Upload sample files to test processing
3. **Review Monitoring**: Check Application Insights and Log Analytics
4. **Configure Alerts**: Set up monitoring alerts for production use
5. **Scale as Needed**: Adjust resource sizes based on your workload

## 🎉 Success!

Once deployed, you'll have:
- ✅ Azure Data Lake Storage Gen2 for scalable storage
- ✅ Cognitive Services for AI processing
- ✅ Machine Learning workspace for custom models
- ✅ Data Factory for ETL pipelines
- ✅ Event Hub for real-time processing
- ✅ Comprehensive monitoring and logging
- ✅ Security with Key Vault and private networking

Your AI Content Lake Platform is ready to process and analyze content at scale!
