#!/bin/bash
# Azure AI Content Lake - Prerequisites Setup Script

echo "🔧 Setting up prerequisites for Azure AI Content Lake deployment..."

# Function to install Azure CLI on macOS without Homebrew
install_azure_cli_macos() {
    echo "Installing Azure CLI using direct installer..."
    
    # Download and install Azure CLI
    curl -L https://aka.ms/InstallAzureCLIDarwin -o azure-cli.pkg
    sudo installer -pkg azure-cli.pkg -target /
    rm azure-cli.pkg
    
    # Add to PATH if needed
    export PATH="/usr/local/bin:$PATH"
    echo 'export PATH="/usr/local/bin:$PATH"' >> ~/.zshrc
    
    echo "✅ Azure CLI installed successfully"
}

# Function to install Terraform on macOS without Homebrew
install_terraform_macos() {
    echo "Installing Terraform..."
    
    # Get latest Terraform version
    TERRAFORM_VERSION=$(curl -s https://api.github.com/repos/hashicorp/terraform/releases/latest | grep tag_name | cut -d '"' -f 4 | cut -d 'v' -f 2)
    
    # Download and install Terraform
    curl -L "https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_darwin_amd64.zip" -o terraform.zip
    unzip terraform.zip
    sudo mv terraform /usr/local/bin/
    rm terraform.zip
    
    echo "✅ Terraform installed successfully"
}

# Check if running on macOS or Linux
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "📱 Detected macOS"
    
    # Check if user wants to use Homebrew or direct installation
    if command -v brew &> /dev/null; then
        echo "🍺 Homebrew detected, using Homebrew for installation..."
        USE_BREW=true
    else
        echo "📦 Homebrew not found. Using direct installation method..."
        echo "ℹ️  You can install Homebrew later if you prefer: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        USE_BREW=false
    fi
    
    # Install Azure CLI
    if ! command -v az &> /dev/null; then
        if $USE_BREW; then
            echo "Installing Azure CLI with Homebrew..."
            brew update && brew install azure-cli
        else
            install_azure_cli_macos
        fi
    else
        echo "✅ Azure CLI already installed"
    fi
    
    # Install Terraform
    if ! command -v terraform &> /dev/null; then
        if $USE_BREW; then
            echo "Installing Terraform with Homebrew..."
            brew install terraform
        else
            install_terraform_macos
        fi
    else
        echo "✅ Terraform already installed"
    fi
    
    # Install Python 3.9+ (should be available on modern macOS)
    if ! command -v python3 &> /dev/null; then
        echo "⚠️  Python 3 not found. Please install Python from https://python.org/downloads/"
        echo "Or install Xcode Command Line Tools: xcode-select --install"
    else
        echo "✅ Python 3 already installed"
    fi
    
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "🐧 Detected Linux"
    
    # Install Azure CLI
    if ! command -v az &> /dev/null; then
        echo "Installing Azure CLI..."
        curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
    fi
    
    # Install Terraform
    if ! command -v terraform &> /dev/null; then
        echo "Installing Terraform..."
        wget -O- https://apt.releases.hashicorp.com/gpg | gpg --dearmor | sudo tee /usr/share/keyrings/hashicorp-archive-keyring.gpg
        echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
        sudo apt update && sudo apt install terraform
    fi
    
    # Install Python 3.9+
    if ! command -v python3 &> /dev/null; then
        echo "Installing Python..."
        sudo apt update && sudo apt install python3 python3-pip python3-venv
    fi
fi

echo "✅ Prerequisites setup complete!"
echo ""
echo "📋 Verifying installations:"
az --version
terraform --version
python3 --version

echo ""
echo "🚀 Next steps:"
echo "1. Run: az login"
echo "2. Run: python scripts/deploy.py --environment dev"
