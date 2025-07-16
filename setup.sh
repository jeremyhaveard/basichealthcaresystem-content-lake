#!/bin/bash
# Azure AI Content Lake - Prerequisites Setup Script

echo "🔧 Setting up prerequisites for Azure AI Content Lake deployment..."

# Check if running on macOS or Linux
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "📱 Detected macOS"

    # Check if Homebrew is available
    if command -v brew &> /dev/null; then
        echo "🍺 Using Homebrew for installations..."
        USE_HOMEBREW=true
    else
        echo "⚠️  Homebrew not found. Using alternative installation methods..."
        USE_HOMEBREW=false
    fi

    # Install Azure CLI
    if ! command -v az &> /dev/null; then
        echo "Installing Azure CLI..."
        if $USE_HOMEBREW; then
            brew update && brew install azure-cli
        else
            # Direct installation without Homebrew
            echo "Downloading Azure CLI installer..."
            curl -L https://aka.ms/InstallAzureCli | bash
            # Add to PATH for current session
            export PATH="$HOME/.local/bin:$PATH"
        fi
    else
        echo "✅ Azure CLI already installed"
    fi

    # Install Terraform
    if ! command -v terraform &> /dev/null; then
        echo "Installing Terraform..."
        if $USE_HOMEBREW; then
            brew install terraform
        else
            # Download and install Terraform manually
            echo "Downloading Terraform..."
            TERRAFORM_VERSION="1.5.0"
            mkdir -p ~/bin
            cd ~/bin
            curl -O "https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_darwin_amd64.zip"
            unzip "terraform_${TERRAFORM_VERSION}_darwin_amd64.zip"
            rm "terraform_${TERRAFORM_VERSION}_darwin_amd64.zip"
            chmod +x terraform
            # Add to PATH for current session
            export PATH="$HOME/bin:$PATH"
            echo "Terraform installed to ~/bin/terraform"
        fi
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

# Set up PATH for current session (if tools were installed manually)
if [[ "$OSTYPE" == "darwin"* ]] && ! command -v brew &> /dev/null; then
    echo "📝 Setting up PATH for current session..."
    export PATH="$HOME/bin:$HOME/.local/bin:$PATH"
    
    echo "To make PATH changes permanent, add these lines to your ~/.zshrc or ~/.bash_profile:"
    echo 'export PATH="$HOME/bin:$HOME/.local/bin:$PATH"'
    echo ""
fi

echo "📋 Verifying installations:"
if command -v az &> /dev/null; then
    az --version | head -1
else
    echo "❌ Azure CLI not found in PATH"
fi

if command -v terraform &> /dev/null; then
    terraform --version | head -1
else
    echo "❌ Terraform not found in PATH"
fi

if command -v python3 &> /dev/null; then
    python3 --version
else
    echo "❌ Python3 not found"
fi

echo ""
echo "🚀 Next steps:"
echo "1. Run: az login"
echo "2. Run: python scripts/deploy.py --environment dev"
