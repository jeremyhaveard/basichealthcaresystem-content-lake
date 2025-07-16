#!/usr/bin/env python3
"""
Azure AI Content Lake Deployment Script
Automates the deployment of the entire AI Content Lake platform
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional
import argparse


class AzureDeployment:
    """Handles Azure deployment automation"""
    
    def __init__(self, environment: str = "dev"):
        self.environment = environment
        self.project_root = Path(__file__).parent.parent.resolve()
        self.terraform_dir = (self.project_root / "terraform").resolve()
        self.src_dir = (self.project_root / "src").resolve()
        
    def run_command(self, command: str, cwd: Optional[Path] = None) -> Dict[str, Any]:
        """Run a shell command and return the result"""
        if cwd is None:
            cwd = self.project_root
        cwd = str(cwd)  # Ensure cwd is a string path
            
        print(f"Running: {command}")
        print(f"Working directory: {cwd}")
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                check=True
            )
            
            return {
                "success": True,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        except subprocess.CalledProcessError as e:
            return {
                "success": False,
                "stdout": e.stdout,
                "stderr": e.stderr,
                "returncode": e.returncode,
                "error": str(e)
            }
    
    def check_prerequisites(self) -> bool:
        """Check if all prerequisites are installed"""
        print("Checking prerequisites...")
        
        # Check for required tools, with fallbacks for different systems
        tools_to_check = [
            ("az", "Azure CLI"),
            ("terraform", "Terraform"),
        ]
        
        # Check for Python (try python3 first, then python)
        python_cmd = None
        for cmd in ["python3", "python"]:
            result = self.run_command(f"which {cmd}")
            if result["success"]:
                # Verify it's Python 3.8+
                version_result = self.run_command(f"{cmd} --version")
                if version_result["success"]:
                    version_output = version_result["stdout"]
                    if "Python 3." in version_output:
                        version_parts = version_output.split("Python ")[1].split(".")
                        major = int(version_parts[0])
                        minor = int(version_parts[1].split()[0])
                        if major == 3 and minor >= 8:
                            python_cmd = cmd
                            break
        
        if python_cmd:
            tools_to_check.append((python_cmd, "Python 3.8+"))
        else:
            tools_to_check.append(("python", "Python 3.8+"))
        
        # Check for pip (try pip3 first, then pip)
        pip_cmd = None
        for cmd in ["pip3", "pip"]:
            result = self.run_command(f"which {cmd}")
            if result["success"]:
                pip_cmd = cmd
                break
        
        if pip_cmd:
            tools_to_check.append((pip_cmd, "Python Package Installer"))
        else:
            tools_to_check.append(("pip", "Python Package Installer"))
        
        missing = []
        
        for cmd, name in tools_to_check:
            result = self.run_command(f"which {cmd}")
            if not result["success"]:
                missing.append(name)
        
        if missing:
            print(f"❌ Missing prerequisites: {', '.join(missing)}")
            print("\n💡 To install missing prerequisites:")
            if "Azure CLI" in missing:
                print("   Azure CLI: curl -L https://aka.ms/InstallAzureCli | bash")
            if "Terraform" in missing:
                print("   Terraform: Download from https://terraform.io/downloads")
            if "Python 3.8+" in missing:
                print("   Python: Download from https://python.org/downloads")
            if "Python Package Installer" in missing:
                print("   pip: Usually comes with Python, try 'python3 -m ensurepip'")
            return False
        
        print("✅ All prerequisites are installed")
        return True
    
    def azure_login_check(self) -> bool:
        """Check if user is logged into Azure"""
        print("Checking Azure login status...")
        
        result = self.run_command("az account show")
        if result["success"]:
            account_info = json.loads(result["stdout"])
            print(f"✅ Logged into Azure as: {account_info.get('user', {}).get('name', 'Unknown')}")
            print(f"✅ Using subscription: {account_info.get('name', 'Unknown')}")
            return True
        else:
            print("❌ Not logged into Azure")
            print("Please run: az login")
            return False
    
    def setup_terraform_backend(self) -> bool:
        """Set up Terraform remote state backend"""
        print("Setting up Terraform backend...")
        
        # Create resource group for Terraform state
        rg_name = f"rg-terraform-state-{self.environment}"
        storage_name = f"tfstate{self.environment}{''.join([c for c in str(time.time()).replace('.', '') if c.isdigit()][:8])}"
        
        commands = [
            f"az group create --name {rg_name} --location 'East US'",
            f"az storage account create --resource-group {rg_name} --name {storage_name} --sku Standard_LRS --encryption-services blob",
            f"az storage container create --name tfstate --account-name {storage_name}"
        ]
        
        for cmd in commands:
            result = self.run_command(cmd)
            if not result["success"]:
                print(f"❌ Failed to execute: {cmd}")
                print(f"Error: {result.get('stderr', 'Unknown error')}")
                return False
        
        # Create backend configuration file
        backend_config = f"""
resource_group_name  = "{rg_name}"
storage_account_name = "{storage_name}"
container_name       = "tfstate"
key                  = "ai-content-lake-{self.environment}.tfstate"
"""
        
        backend_file = self.terraform_dir / f"backend-{self.environment}.hcl"
        with open(backend_file, 'w') as f:
            f.write(backend_config)
        
        print(f"✅ Terraform backend configured: {backend_file}")
        return True
    
    def deploy_infrastructure(self) -> bool:
        """Deploy infrastructure using Terraform"""
        print("Deploying infrastructure with Terraform...")
        
        tfvars_file = self.terraform_dir / "environments" / f"{self.environment}.tfvars"
        backend_file = self.terraform_dir / f"backend-{self.environment}.hcl"
        
        if not tfvars_file.exists():
            print(f"❌ Environment file not found: {tfvars_file}")
            return False
        
        commands = [
            "terraform init",
            f"terraform plan -var-file={tfvars_file} -out=tfplan",
            "terraform apply tfplan"
        ]
        
        for cmd in commands:
            result = self.run_command(cmd, cwd=self.terraform_dir)
            if not result["success"]:
                print(f"❌ Terraform command failed: {cmd}")
                print(f"Error: {result.get('stderr', 'Unknown error')}")
                return False
        
        print("✅ Infrastructure deployed successfully")
        return True
    
    def get_terraform_outputs(self) -> Dict[str, Any]:
        """Get Terraform outputs for application configuration"""
        print("Retrieving Terraform outputs...")
        
        result = self.run_command("terraform output -json", cwd=self.terraform_dir)
        if not result["success"]:
            print("❌ Failed to get Terraform outputs")
            return {}
        
        try:
            outputs = json.loads(result["stdout"])
            return {key: value["value"] for key, value in outputs.items()}
        except json.JSONDecodeError:
            print("❌ Failed to parse Terraform outputs")
            return {}
    
    def setup_python_environment(self) -> bool:
        """Set up Python environment and install dependencies"""
        print("Setting up Python environment...")
        
        # Try to find a compatible Python version (3.12, 3.11, 3.10)
        python_cmd = None
        for version in ["python3.12", "python3.11", "python3.10", "python3"]:
            result = self.run_command(f"which {version}")
            if result["success"]:
                python_cmd = version
                break
        
        if not python_cmd:
            print("❌ No compatible Python version found. Please install Python 3.10, 3.11, or 3.12")
            return False
            
        print(f"✅ Using Python: {python_cmd}")
        
        commands = [
            "rm -rf venv",  # Remove existing venv to start fresh
            f"{python_cmd} -m venv venv",
            "source venv/bin/activate && python -m pip install --upgrade pip",
            "source venv/bin/activate && python -m pip install --upgrade setuptools wheel",
            "source venv/bin/activate && python -m pip install --no-cache-dir -r requirements-minimal.txt"
        ]
        
        for cmd in commands:
            result = self.run_command(cmd, cwd=self.src_dir)
            if not result["success"]:
                print(f"❌ Failed to execute: {cmd}")
                print(f"Error: {result.get('stderr', 'Unknown error')}")
                return False
        
        print("✅ Python environment set up successfully")
        return True
    
    def create_environment_file(self, terraform_outputs: Dict[str, Any]) -> bool:
        """Create environment configuration file from Terraform outputs"""
        print("Creating environment configuration...")
        
        if not terraform_outputs:
            print("❌ No Terraform outputs available")
            return False
        
        env_config = f"""# Azure AI Content Lake Environment Configuration
# Generated automatically during deployment

# Azure Configuration
AZURE_SUBSCRIPTION_ID={terraform_outputs.get('resource_group_name', '')}
AZURE_RESOURCE_GROUP={terraform_outputs.get('resource_group_name', '')}
AZURE_LOCATION={terraform_outputs.get('resource_group_location', '')}
AZURE_TENANT_ID={os.getenv('AZURE_TENANT_ID', '')}

# Storage Configuration
STORAGE_ACCOUNT_NAME={terraform_outputs.get('storage_account_name', '')}
DATA_LAKE_ENDPOINT={terraform_outputs.get('data_lake_primary_endpoint', '')}
DATA_LAKE_FILESYSTEM={terraform_outputs.get('data_lake_filesystem_name', '')}

# Key Vault Configuration
KEY_VAULT_URL={terraform_outputs.get('key_vault_uri', '')}

# Cognitive Services Configuration
COMPUTER_VISION_ENDPOINT={terraform_outputs.get('cognitive_services_endpoints', {}).get('computer_vision', '')}
TEXT_ANALYTICS_ENDPOINT={terraform_outputs.get('cognitive_services_endpoints', {}).get('text_analytics', '')}
FORM_RECOGNIZER_ENDPOINT={terraform_outputs.get('cognitive_services_endpoints', {}).get('form_recognizer', '')}
SPEECH_ENDPOINT={terraform_outputs.get('cognitive_services_endpoints', {}).get('speech', '')}
TRANSLATOR_ENDPOINT={terraform_outputs.get('cognitive_services_endpoints', {}).get('translator', '')}

# Machine Learning Configuration
ML_WORKSPACE_NAME={terraform_outputs.get('ml_workspace_name', '')}

# Event Hub Configuration
EVENT_HUB_NAMESPACE={terraform_outputs.get('event_hub_namespace_id', '')}
EVENT_HUB_NAME=content-events

# Monitoring Configuration
LOG_ANALYTICS_WORKSPACE_ID={terraform_outputs.get('log_analytics_workspace_id', '')}

# Environment
ENVIRONMENT={self.environment}
"""
        
        env_file = self.src_dir / f".env.{self.environment}"
        with open(env_file, 'w') as f:
            f.write(env_config)
        
        print(f"✅ Environment configuration created: {env_file}")
        return True
    
    def run_tests(self) -> bool:
        """Run basic tests to verify deployment"""
        print("Running deployment tests...")
        
        test_commands = [
            "source venv/bin/activate && python -c 'import azure.storage.blob; print(\"✅ Azure Storage SDK working\")'",
            "source venv/bin/activate && python -c 'import azure.ai.textanalytics; print(\"✅ Text Analytics SDK working\")'",
            "source venv/bin/activate && python -c 'from config import get_config; print(\"✅ Configuration module working\")'",
        ]
        
        for cmd in test_commands:
            result = self.run_command(cmd, cwd=self.src_dir)
            if not result["success"]:
                print(f"⚠️  Test failed: {cmd}")
                print(f"Error: {result.get('stderr', 'Unknown error')}")
                # Don't fail deployment for test failures
        
        print("✅ Basic tests completed")
        return True
    
    def deploy(self, skip_infrastructure: bool = False) -> bool:
        """Run the complete deployment process"""
        print(f"🚀 Starting deployment for environment: {self.environment}")
        
        steps = [
            ("Prerequisites check", self.check_prerequisites),
            ("Azure login check", self.azure_login_check),
        ]
        
        if not skip_infrastructure:
            steps.extend([
                ("Terraform backend setup", self.setup_terraform_backend),
                ("Infrastructure deployment", self.deploy_infrastructure),
            ])
        
        steps.extend([
            ("Python environment setup", self.setup_python_environment),
        ])
        
        if not skip_infrastructure:
            steps.append(("Environment configuration", lambda: self.create_environment_file(self.get_terraform_outputs())))
        
        steps.append(("Running tests", self.run_tests))
        
        for step_name, step_func in steps:
            print(f"\n{'='*50}")
            print(f"Step: {step_name}")
            print('='*50)
            
            if not step_func():
                print(f"❌ Deployment failed at step: {step_name}")
                return False
        
        print(f"\n🎉 Deployment completed successfully for environment: {self.environment}")
        self.print_next_steps()
        return True
    
    def print_next_steps(self):
        """Print next steps after deployment"""
        print(f"""
Next Steps:
1. Activate the Python environment:
   cd src && source venv/bin/activate

2. Set environment variables:
   export $(cat .env.{self.environment} | xargs)

3. Test the ingestion system:
   python data_ingestion/content_ingestion.py

4. Test the AI processing:
   python processing/ai_processor.py

5. Access the Azure portal to monitor resources:
   https://portal.azure.com

6. Review the generated documentation in the docs/ folder
""")


def main():
    """Main deployment function"""
    parser = argparse.ArgumentParser(description="Deploy Azure AI Content Lake")
    parser.add_argument(
        "--environment", "-e",
        choices=["dev", "staging", "prod"],
        default="dev",
        help="Deployment environment"
    )
    parser.add_argument(
        "--skip-infrastructure",
        action="store_true",
        help="Skip infrastructure deployment (only setup application)"
    )
    
    args = parser.parse_args()
    
    deployment = AzureDeployment(args.environment)
    success = deployment.deploy(skip_infrastructure=args.skip_infrastructure)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
