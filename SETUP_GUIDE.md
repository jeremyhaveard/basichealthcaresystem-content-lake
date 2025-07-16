# 🚀 Azure AI Content Lake - Complete Setup Guide

## Quick Setup (Choose Your Method)

### Method 1: Automated Setup Script (Recommended)
```bash
# Make the script executable
chmod +x setup.sh

# Run the setup script
./setup.sh
```

### Method 2: Manual Installation (If script fails)

#### For macOS (without Homebrew):

**Install Azure CLI:**
```bash
# Direct installation
curl -L https://aka.ms/InstallAzureCli | bash

# Add to PATH
export PATH="$HOME/.local/bin:$PATH"

# Verify installation
az --version
```

**Install Terraform:**
```bash
# Create bin directory
mkdir -p ~/bin

# Download Terraform
cd ~/bin
curl -O "https://releases.hashicorp.com/terraform/1.5.0/terraform_1.5.0_darwin_amd64.zip"
unzip terraform_1.5.0_darwin_amd64.zip
rm terraform_1.5.0_darwin_amd64.zip
chmod +x terraform

# Add to PATH
export PATH="$HOME/bin:$PATH"

# Verify installation
terraform --version
```

**Python (usually pre-installed on macOS):**
```bash
# Check if Python 3.9+ is available
python3 --version

# If not available, download from python.org
# https://www.python.org/downloads/
```

#### For Linux:

**Install Azure CLI:**
```bash
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

**Install Terraform:**
```bash
wget -O- https://apt.releases.hashicorp.com/gpg | gpg --dearmor | sudo tee /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install terraform
```

**Install Python:**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

## Step-by-Step Project Setup

### 1. Prerequisites Installation
Run one of the installation methods above, then verify:
```bash
az --version
terraform --version
python3 --version
```

### 2. Azure Authentication
```bash
# Login to Azure
az login

# List available subscriptions
az account list --output table

# Set your preferred subscription
az account set --subscription "Your Subscription Name"

# Verify current subscription
az account show
```

### 3. Project Configuration

#### Set up Python Environment:
```bash
cd src
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

#### Configure Environment Variables:
```bash
# Copy example environment file
cp .env.example .env.dev  # If it exists

# Or set required variables manually
export AZURE_SUBSCRIPTION_ID="your-subscription-id"
export AZURE_TENANT_ID="your-tenant-id"
```

### 4. Deploy the Infrastructure

#### Option A: Automated Deployment (Recommended)
```bash
# Deploy development environment
python scripts/deploy.py --environment dev
```

#### Option B: Manual Terraform Deployment
```bash
cd terraform

# Initialize Terraform
terraform init

# Plan the deployment
terraform plan -var-file="environments/dev.tfvars" -out=tfplan

# Review the plan and apply
terraform apply tfplan
```

### 5. Verify Deployment
```bash
# Check deployed resources
az group list --query "[?contains(name, 'ai-content-lake')]" --output table

# Test application configuration
cd src
source venv/bin/activate
python -c "from config import get_config; print('✅ Configuration loaded successfully')"
```

## Troubleshooting

### Common Issues:

#### 1. PATH Issues (Tools not found)
```bash
# Add tools to PATH for current session
export PATH="$HOME/bin:$HOME/.local/bin:$PATH"

# Make permanent by adding to ~/.zshrc or ~/.bash_profile
echo 'export PATH="$HOME/bin:$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

#### 2. Azure Login Issues
```bash
# Clear cached credentials
az logout
az cache purge

# Login again
az login --use-device-code  # Alternative login method
```

#### 3. Permission Issues
```bash
# Check your Azure permissions
az role assignment list --assignee $(az account show --query user.name -o tsv)

# You need at least "Contributor" role on the subscription
```

#### 4. Terraform State Issues
```bash
# If Terraform state is locked
cd terraform
terraform force-unlock <lock-id>

# If you need to start fresh
rm -rf .terraform terraform.tfstate*
terraform init
```

#### 5. Python/pip Issues
```bash
# Update pip and setuptools
python3 -m pip install --upgrade pip setuptools wheel

# If you get permission errors, use --user flag
pip install --user -r requirements.txt
```

## Alternative Setup Methods

### Using Docker (If you prefer containerized setup)
```bash
# Build the Docker container
docker build -t ai-content-lake .

# Run setup in container
docker run -it --mount type=bind,source="$(pwd)",target=/app ai-content-lake bash
```

### Using GitHub Codespaces
1. Open the repository in GitHub
2. Click "Code" → "Open with Codespaces"
3. Wait for the environment to setup
4. Run `./setup.sh` in the terminal

### Using VS Code Dev Containers
1. Install the "Dev Containers" extension
2. Open the project in VS Code
3. Press `Cmd+Shift+P` (or `Ctrl+Shift+P`) → "Dev Containers: Reopen in Container"

## What Gets Deployed

After successful setup and deployment, you'll have:

- ✅ **Azure Data Lake Storage Gen2** - Scalable content storage
- ✅ **Azure Cognitive Services** - AI processing capabilities
- ✅ **Azure Machine Learning** - Custom ML model workspace
- ✅ **Azure Data Factory** - ETL/ELT pipeline orchestration
- ✅ **Azure Synapse Analytics** - Big data processing
- ✅ **Azure Event Hub** - Real-time data streaming
- ✅ **Azure Key Vault** - Secure credential management
- ✅ **Monitoring & Logging** - Application Insights & Log Analytics

## Next Steps

Once setup is complete:

1. **Explore the Platform**: Visit [Azure Portal](https://portal.azure.com) and search for "ai-content-lake"
2. **Test Data Ingestion**: Try uploading sample files
3. **Review Documentation**: Check `docs/` folder for detailed guides
4. **Configure Pipelines**: Set up your data processing workflows
5. **Monitor & Scale**: Use Azure Monitor for operational insights

## Getting Help

If you encounter issues:
1. Check the troubleshooting section above
2. Review the detailed documentation in `docs/`
3. Check Azure service health: [status.azure.com](https://status.azure.com)
4. Review the project's GitHub issues

## Cost Management

- **Development Environment**: ~$100-200/month
- **Production Environment**: ~$500-1000/month
- Use Azure Cost Management to monitor spending
- Consider using Azure Reservations for cost savings

Ready to get started? Run `./setup.sh` and follow the prompts!
