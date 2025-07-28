# 🏥 Basic Healthcare System - Content Lake Platform (POC)

A production-ready Azure healthcare data platform with AI capabilities, designed for Proof-of-Concept deployment with enterprise-grade security and automated CI/CD.

## ✨ Features

- 🔄 **Automated CI/CD**: GitHub Actions with production deployment
- 🏗️ **Infrastructure as Code**: Terraform with remote state management
- 🔐 **Enterprise Security**: Azure Key Vault, managed identities, network isolation
- 🤖 **AI-Powered Processing**: Azure Cognitive Services integration
- 📊 **Production Monitoring**: Application Insights and Log Analytics
- � **Simplified Deployment**: Single production environment for POC
- 📈 **Scalable Architecture**: Azure Data Lake Gen2 ready for expansion

## 🎯 POC Focus

This configuration is optimized for:
- **Single Production Environment**: Streamlined for POC development
- **Production-Grade Security**: IP restrictions, encryption, monitoring
- **Easy Scaling**: Ready to expand to multi-environment later
- **Rapid Deployment**: Push to `main` branch and deploy automatically

## 🏗️ Architecture Overview

This solution provides:
- **Azure Data Lake Storage Gen2** for scalable content storage
- **Azure Cognitive Services** for AI processing (Computer Vision, Text Analytics)
- **Azure Key Vault** for secure credential management
- **Application Insights & Log Analytics** for monitoring
- **Terraform Modules** for reusable infrastructure components
- **GitHub Actions** for automated deployment and testing

## 📁 Project Structure

```
├── .github/workflows/       # CI/CD pipelines
│   └── ci-cd.yml           # Main GitHub Actions workflow
├── terraform/              # Infrastructure as Code
│   ├── modules/            # Reusable Terraform modules
│   │   └── healthcare-platform/  # Main platform module
│   ├── environments/       # Environment-specific configurations
│   │   ├── dev.tfvars     # Development environment
│   │   ├── staging.tfvars # Staging environment
│   │   └── prod.tfvars    # Production environment
│   ├── backend-*.hcl      # Terraform remote state configuration
│   ├── main.tf            # Main Terraform configuration
│   ├── variables.tf       # Variable definitions
│   └── outputs.tf         # Output definitions
├── src/                   # Application code
│   ├── data_ingestion/    # Data ingestion scripts
│   ├── processing/        # Data processing pipelines
│   └── config.py          # Configuration management
├── scripts/               # Deployment and utility scripts
│   ├── setup-terraform-backend.sh  # Terraform state setup
│   └── deploy.py          # Legacy deployment script
├── docs/                  # Documentation
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Azure CLI (v2.0+)
- GitHub repository with Actions enabled
- Azure subscription with appropriate permissions

### 1. Initial Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd basichealthcaresystem-content-lake

# Setup Terraform remote state backend
./scripts/setup-terraform-backend.sh
```

### 2. Configure GitHub Actions

Follow the detailed guide: [Azure Service Principal Setup](AZURE_SERVICE_PRINCIPAL_SETUP.md)

1. Create Azure Service Principal
2. Add `AZURE_CREDENTIALS` secret to GitHub repository
3. Configure additional secrets if needed

### 3. Deploy Infrastructure

#### Automatic Deployment (Recommended)

**Development Environment:**
```bash
git checkout develop
git add .
git commit -m "Initial deployment"
git push origin develop
```

**Production Environment:**
1. Go to GitHub repository → Actions
2. Select "Basic Healthcare System - CI/CD Pipeline"
3. Click "Run workflow"
4. Choose environment: `prod` and action: `apply`

#### Manual Deployment (Optional)

```bash
cd terraform
terraform init -backend-config=backend-dev.hcl
terraform plan -var-file="environments/dev.tfvars"
terraform apply
```

## 🔄 CI/CD Pipeline

### Workflow Triggers

| Trigger | Environment | Action |
|---------|-------------|--------|
| Push to `develop` | Development | Auto-deploy |
| Push to `main` | Staging | Auto-deploy |
| Manual workflow | Production | Manual approval |
| Pull Request | All | Validation only |

### Pipeline Stages

1. **Code Quality & Testing**
   - Python syntax validation
   - Code linting and security checks
   - Dependency scanning

2. **Terraform Validation**
   - Format checking
   - Configuration validation
   - Plan generation and artifact storage

3. **Environment Deployment**
   - Infrastructure provisioning
   - Application configuration
   - Health checks and validation

4. **Monitoring & Notifications**
   - Deployment status reporting
   - Azure Portal links
   - Success/failure notifications

## 🌍 Environment Configuration

### Development (`dev`)
- **Purpose**: Development and testing
- **Features**: Cost-optimized, relaxed security
- **Storage**: LRS replication
- **Monitoring**: 30-day retention

### Staging (`staging`)
- **Purpose**: Pre-production testing
- **Features**: Production-like configuration
- **Storage**: LRS replication
- **Monitoring**: Extended retention

### Production (`prod`)
- **Purpose**: Live environment
- **Features**: High availability, enhanced security
- **Storage**: GRS replication
- **Monitoring**: 90-day retention
- **Security**: Private endpoints, restricted access

## 🔐 Security Features

### Infrastructure Security
- **Network Isolation**: Private endpoints in production
- **Access Control**: Azure RBAC with least privilege
- **Encryption**: TLS 1.2+ and encryption at rest
- **Key Management**: Azure Key Vault integration

### Application Security
- **Managed Identity**: Azure AD integration
- **Secret Management**: Centralized in Key Vault
- **Audit Logging**: Comprehensive activity tracking
- **Network Security**: NSG rules and firewall policies

## 📊 Monitoring & Operations

### Monitoring Stack
- **Application Insights**: Application performance monitoring
- **Log Analytics**: Centralized logging and querying
- **Azure Monitor**: Infrastructure monitoring
- **Alerts**: Proactive issue detection

### Key Metrics
- Resource utilization and performance
- Application errors and response times
- Security events and access patterns
- Cost optimization opportunities

## 🛠️ Operations

### Daily Tasks
- Monitor GitHub Actions workflow status
- Check Azure resource health in portal
- Review Application Insights for errors

### Weekly Tasks
- Review security and access logs
- Check cost management reports
- Update dependencies if needed

### Monthly Tasks
- Rotate access keys and secrets
- Review and update documentation
- Perform disaster recovery testing

## 🚨 Troubleshooting

### Common Issues

**GitHub Actions Failures:**
1. Check Actions tab for detailed logs
2. Verify AZURE_CREDENTIALS secret
3. Ensure service principal permissions

**Terraform State Issues:**
```bash
# Check state backend access
az storage blob list --container-name tfstate --account-name stterraformstate001bhc

# Unlock state if needed (use carefully)
terraform force-unlock <LOCK_ID>
```

**Resource Naming Conflicts:**
- Storage account names must be globally unique
- Update names in environment `.tfvars` files
- Check Azure portal for existing resources

## 📚 Documentation

- [GitHub Actions Deployment Guide](GITHUB_ACTIONS_DEPLOYMENT.md)
- [Azure Service Principal Setup](AZURE_SERVICE_PRINCIPAL_SETUP.md)
- [Architecture Documentation](docs/ARCHITECTURE.md)
- [Operations Guide](docs/OPERATIONS.md)

## 🔗 Quick Links

- [Azure Portal](https://portal.azure.com)
- [GitHub Actions](../../actions)
- [Terraform Registry](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [Azure Documentation](https://docs.microsoft.com/azure/)

## 📄 License

MIT License - see [LICENSE](LICENSE.txt) file for details.

## 🆘 Support

For support:
1. Check the troubleshooting guides
2. Review GitHub Actions logs
3. Check Azure service health status
4. Contact your cloud operations team

---

**🏥 Basic Healthcare System** - Empowering healthcare with secure, scalable cloud infrastructure.
