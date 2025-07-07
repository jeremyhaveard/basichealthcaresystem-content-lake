# Azure AI Content Lake Platform - Deployment Guide

## Prerequisites

Before deploying the Azure AI Content Lake Platform, ensure you have the following prerequisites installed and configured:

### Required Software
- **Azure CLI** (version 2.0 or later)
- **Terraform** (version 1.0 or later)
- **Python** (version 3.8 or later)
- **Git** (for repository management)

### Azure Requirements
- **Azure Subscription** with appropriate permissions
- **Service Principal** or **User Account** with:
  - Contributor role on the subscription
  - User Access Administrator role (for RBAC assignments)
- **Azure AD Tenant** access

### Installation Commands

```bash
# Install Azure CLI (macOS)
brew install azure-cli

# Install Azure CLI (Linux)
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Install Terraform
brew install terraform  # macOS
# OR download from https://terraform.io/downloads

# Verify installations
az --version
terraform --version
python --version
```

## Quick Start Deployment

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd azure-ai-content-lake

# Make deployment script executable
chmod +x scripts/deploy.py
```

### 2. Azure Login

```bash
# Login to Azure
az login

# Set your subscription (if you have multiple)
az account set --subscription "Your Subscription Name"

# Verify login
az account show
```

### 3. Deploy Infrastructure

```bash
# Deploy development environment
python scripts/deploy.py --environment dev

# Deploy production environment
python scripts/deploy.py --environment prod
```

### 4. Verify Deployment

```bash
# Check resource group
az group list --query "[?contains(name, 'ai-content-lake')]"

# Test the application
cd src
source venv/bin/activate
python -c "from config import get_config; print('✅ Configuration loaded successfully')"
```

## Detailed Deployment Steps

### Step 1: Environment Configuration

#### Development Environment

The development environment is configured for cost optimization and ease of testing:

```bash
# Deploy with development settings
python scripts/deploy.py --environment dev
```

**Development Features:**
- Basic SKU services (lower cost)
- Relaxed network security (easier access)
- Shorter retention periods
- Auto-shutdown for compute resources

#### Production Environment

The production environment prioritizes security, performance, and reliability:

```bash
# Deploy with production settings
python scripts/deploy.py --environment prod
```

**Production Features:**
- Premium SKU services (high performance)
- Full network isolation with private endpoints
- Extended retention periods
- High availability configurations
- Advanced monitoring and alerting

### Step 2: Infrastructure Components

The deployment creates the following Azure resources:

#### Core Infrastructure
- **Resource Group**: Container for all resources
- **Virtual Network**: Isolated network environment
- **Subnets**: Segmented network areas for different services
- **Network Security Groups**: Traffic control and security
- **Key Vault**: Secure credential management

#### Storage Services
- **Storage Account**: Primary data storage
- **Data Lake Gen2**: Hierarchical namespace for analytics
- **Blob Containers**: Additional file storage

#### AI and Analytics Services
- **Cognitive Services**: Multiple AI service endpoints
- **Machine Learning Workspace**: ML model development and deployment
- **Synapse Analytics**: Big data processing
- **Data Factory**: ETL/ELT pipeline orchestration
- **Event Hub**: Real-time data streaming

#### Monitoring and Management
- **Log Analytics Workspace**: Centralized logging
- **Application Insights**: Application performance monitoring
- **Container Registry**: Docker image management

### Step 3: Application Setup

After infrastructure deployment, the application components are configured:

#### Python Environment
```bash
cd src
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Environment Configuration
The deployment script automatically creates environment-specific configuration files:

```bash
# Development configuration
.env.dev

# Production configuration  
.env.prod
```

#### Testing the Setup
```bash
# Load environment variables
export $(cat .env.dev | xargs)

# Test ingestion system
python data_ingestion/content_ingestion.py

# Test AI processing
python processing/ai_processor.py
```

## Advanced Deployment Options

### Custom Configuration

#### Modifying Terraform Variables

Edit the environment-specific variable files:

```bash
# Edit development configuration
vim terraform/environments/dev.tfvars

# Edit production configuration
vim terraform/environments/prod.tfvars
```

Key configurable parameters:
- Virtual network address spaces
- Storage account replication type
- Cognitive Services SKUs
- Machine Learning workspace features
- Event Hub capacity
- Log retention periods

#### Custom Deployment

```bash
# Deploy only infrastructure (skip application setup)
python scripts/deploy.py --skip-infrastructure

# Deploy with custom Terraform variables
cd terraform
terraform plan -var-file="environments/custom.tfvars"
terraform apply
```

### Multi-Region Deployment

For high availability and disaster recovery:

```bash
# Deploy primary region
python scripts/deploy.py --environment prod

# Deploy secondary region (modify location in tfvars)
python scripts/deploy.py --environment prod-dr
```

### Hybrid Deployment

For hybrid cloud scenarios:

1. Deploy core infrastructure in Azure
2. Configure on-premises data connectors
3. Set up secure VPN or ExpressRoute connections
4. Configure hybrid data pipelines

## Post-Deployment Configuration

### 1. Security Hardening

#### Network Security
```bash
# Review and restrict network access
az network nsg rule list --resource-group rg-ai-content-lake-prod --nsg-name nsg-ai-content-lake-prod

# Configure private endpoints
az network private-endpoint list --resource-group rg-ai-content-lake-prod
```

#### Access Control
```bash
# Review role assignments
az role assignment list --resource-group rg-ai-content-lake-prod

# Add user access
az role assignment create \
  --assignee user@company.com \
  --role "Storage Blob Data Contributor" \
  --resource-group rg-ai-content-lake-prod
```

### 2. Data Pipeline Configuration

#### Data Factory Setup
1. Access Azure Data Factory in the portal
2. Configure linked services for data sources
3. Create and schedule data pipelines
4. Set up monitoring and alerts

#### Event Hub Configuration
1. Create event hub consumers
2. Configure scaling rules
3. Set up retention policies
4. Configure monitoring

### 3. Monitoring Setup

#### Application Insights
```bash
# Get instrumentation key
az monitor app-insights component show \
  --app ai-content-lake-prod \
  --resource-group rg-ai-content-lake-prod \
  --query instrumentationKey
```

#### Custom Dashboards
1. Create Power BI workspace
2. Connect to Data Lake and Synapse
3. Build monitoring dashboards
4. Set up automated reports

### 4. Backup and Disaster Recovery

#### Storage Backup
```bash
# Enable soft delete
az storage account blob-service-properties update \
  --account-name <storage-account> \
  --enable-delete-retention true \
  --delete-retention-days 30
```

#### Database Backup
- Configure automated backups for SQL pools
- Set up geo-redundant storage
- Test recovery procedures

## Troubleshooting

### Common Issues

#### Terraform State Lock
```bash
# If Terraform state is locked
terraform force-unlock <lock-id>
```

#### Permission Errors
```bash
# Check current Azure login
az account show

# Re-login if needed
az login --service-principal -u <app-id> -p <password> --tenant <tenant>
```

#### Resource Naming Conflicts
- Storage account names must be globally unique
- Check for naming conflicts in the portal
- Modify resource naming in Terraform variables

#### Network Connectivity Issues
```bash
# Test connectivity to services
az network nic show-effective-route-table \
  --resource-group rg-ai-content-lake-prod \
  --name <nic-name>
```

### Logs and Diagnostics

#### Terraform Logs
```bash
# Enable detailed Terraform logging
export TF_LOG=DEBUG
terraform apply
```

#### Azure Deployment Logs
```bash
# Check deployment history
az deployment group list --resource-group rg-ai-content-lake-prod
```

#### Application Logs
```bash
# View Application Insights logs
az monitor app-insights query \
  --app ai-content-lake-prod \
  --analytics-query "traces | limit 50"
```

## Cleanup

### Destroy Resources

```bash
# Destroy infrastructure
cd terraform
terraform destroy -var-file="environments/dev.tfvars"

# Delete resource groups
az group delete --name rg-ai-content-lake-dev --yes --no-wait
```

### Selective Cleanup

```bash
# Remove specific resources
terraform destroy -target=azurerm_cognitive_account.computer_vision
```

## Next Steps

After successful deployment:

1. **Review the [Architecture Guide](ARCHITECTURE.md)** for detailed system understanding
2. **Explore the [API Documentation](API.md)** for integration details
3. **Check the [User Guide](USER_GUIDE.md)** for operational procedures
4. **Set up monitoring dashboards** using the provided templates
5. **Configure data pipelines** for your specific use cases
6. **Implement security best practices** from the security checklist

## Support

For deployment issues:
1. Check the troubleshooting section above
2. Review Azure service health status
3. Consult Azure documentation for specific services
4. Contact your Azure support representative

For application issues:
1. Check application logs in Application Insights
2. Review the configuration files
3. Verify all dependencies are installed
4. Test individual components separately
