#!/bin/bash
# Azure AI Content Lake - User-Space Installation (No sudo required)

echo "🔧 Installing Azure CLI and Terraform in user space (no sudo required)..."

# Create local bin directory if it doesn't exist
mkdir -p ~/bin

# Install Azure CLI using pip (user installation)
echo "📦 Installing Azure CLI via pip..."
python3 -m pip install --user azure-cli

# Add to PATH
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
echo 'export PATH="$HOME/bin:$PATH"' >> ~/.zshrc
export PATH="$HOME/.local/bin:$PATH"
export PATH="$HOME/bin:$PATH"

# Install Terraform in user space
echo "📦 Installing Terraform in user directory..."
TERRAFORM_VERSION="1.5.0"
curl -L "https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_darwin_amd64.zip" -o terraform.zip
unzip terraform.zip
mv terraform ~/bin/
rm terraform.zip

echo "✅ Installation complete!"
echo ""
echo "🔄 Please restart your terminal or run:"
echo "source ~/.zshrc"
echo ""
echo "Then verify installation:"
echo "az --version"
echo "terraform --version"
echo ""
echo "🚀 Next steps:"
echo "1. Run: az login"
echo "2. Run: python scripts/deploy.py --environment dev"
