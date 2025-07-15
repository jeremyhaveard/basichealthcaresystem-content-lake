#!/bin/bash
# Azure AI Content Lake - Prerequisites Setup Script

echo "🔧 Setting up prerequisites for Azure AI Content Lake deployment..."

# Check if running on macOS or Linux
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "📱 Detected macOS"

    # Ensure Homebrew is installed
    if ! command -v brew &> /dev/null; then
        echo "❌ Homebrew not found. Please install Homebrew first: /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi

    echo "🍺 Using Homebrew for all installations..."

    # Azure CLI
    if ! command -v az &> /dev/null; then
        echo "Installing Azure CLI with Homebrew..."
        brew update && brew install azure-cli
    else
        echo "✅ Azure CLI already installed"
    fi

    # Install Terraform
    if ! command -v terraform &> /dev/null; then
        echo "Installing Terraform with Homebrew..."
        brew install terraform
    else
        echo "✅ Terraform already installed"
    fi

    # Install Python 3.9+ (Homebrew's python@3 is usually latest)
    PYTHON_CMD=""
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_CMD="python"
    fi

    PYTHON_OK=false
    if [ -n "$PYTHON_CMD" ]; then
        PYTHON_VERSION=$($PYTHON_CMD -c 'import sys; print("{}.{}.{}".format(*sys.version_info[:3]))')
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
        if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 9 ]; then
            PYTHON_OK=true
        fi
    fi

    if ! $PYTHON_OK; then
        echo "Installing Python 3.9+ with Homebrew..."
        brew install python
    else
        echo "✅ Python $PYTHON_VERSION already installed"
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
