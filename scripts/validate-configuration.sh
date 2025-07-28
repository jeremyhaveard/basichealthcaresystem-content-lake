#!/bin/bash

# Basic Healthcare System - Configuration Validation Script
# This script validates the Terraform, Azure, and GitHub Actions configuration

echo "🔍 Basic Healthcare System - Configuration Validation"
echo "=================================================="

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Validation counters
ERRORS=0
WARNINGS=0
CHECKS=0

check_passed() {
    echo -e "✅ ${GREEN}PASS${NC}: $1"
    ((CHECKS++))
}

check_warning() {
    echo -e "⚠️  ${YELLOW}WARN${NC}: $1"
    ((WARNINGS++))
    ((CHECKS++))
}

check_failed() {
    echo -e "❌ ${RED}FAIL${NC}: $1"
    ((ERRORS++))
    ((CHECKS++))
}

echo ""
echo "🏗️  Checking Terraform Configuration..."
echo "----------------------------------------"

# Check if terraform directory exists
if [ -d "terraform" ]; then
    check_passed "Terraform directory exists"
else
    check_failed "Terraform directory not found"
    exit 1
fi

# Check main terraform files
cd terraform

for file in "main.tf" "variables.tf" "outputs.tf"; do
    if [ -f "$file" ]; then
        check_passed "Found $file"
    else
        check_failed "Missing $file"
    fi
done

# Check environment files
for env in "dev" "staging" "prod"; do
    if [ -f "environments/${env}.tfvars" ]; then
        check_passed "Found environment file: ${env}.tfvars"
        
        # Check for required variables in each environment file
        required_vars=("project_name" "environment" "location" "resource_group_name" "storage_account_name" "key_vault_name")
        for var in "${required_vars[@]}"; do
            if grep -q "^${var}" "environments/${env}.tfvars"; then
                check_passed "  Variable '$var' defined in ${env}.tfvars"
            else
                check_failed "  Missing variable '$var' in ${env}.tfvars"
            fi
        done
        
    else
        check_failed "Missing environment file: ${env}.tfvars"
    fi
done

# Check backend configuration files
for env in "dev" "staging" "prod"; do
    if [ -f "backend-${env}.hcl" ]; then
        check_passed "Found backend config: backend-${env}.hcl"
    else
        check_failed "Missing backend config: backend-${env}.hcl"
    fi
done

# Check module structure
if [ -d "modules/healthcare-platform" ]; then
    check_passed "Healthcare platform module directory exists"
    
    module_files=("main.tf" "variables.tf" "outputs.tf")
    for file in "${module_files[@]}"; do
        if [ -f "modules/healthcare-platform/$file" ]; then
            check_passed "  Module file: $file"
        else
            check_failed "  Missing module file: $file"
        fi
    done
else
    check_failed "Healthcare platform module directory not found"
fi

cd ..

echo ""
echo "🚀 Checking GitHub Actions Configuration..."
echo "--------------------------------------------"

# Check GitHub Actions workflow
if [ -f ".github/workflows/ci-cd.yml" ]; then
    check_passed "GitHub Actions workflow file exists"
    
    # Check for required secrets references
    if grep -q "AZURE_CREDENTIALS" ".github/workflows/ci-cd.yml"; then
        check_passed "  AZURE_CREDENTIALS secret referenced"
    else
        check_failed "  Missing AZURE_CREDENTIALS secret reference"
    fi
    
else
    check_failed "GitHub Actions workflow file not found"
fi

echo ""
echo "🐍 Checking Python Configuration..."
echo "------------------------------------"

# Check Python source structure
if [ -d "src" ]; then
    check_passed "Source directory exists"
    
    # Check for requirements files
    if [ -f "src/requirements.txt" ]; then
        check_passed "  Requirements file exists"
    else
        check_warning "  Requirements file not found"
    fi
    
    if [ -f "src/config.py" ]; then
        check_passed "  Configuration file exists"
    else
        check_warning "  Configuration file not found"
    fi
    
else
    check_warning "Source directory not found"
fi

echo ""
echo "📚 Checking Documentation..."
echo "-----------------------------"

# Check for essential documentation
if [ -f "readme.md" ]; then
    check_passed "Documentation: readme.md"
else
    check_warning "Missing documentation: readme.md"
fi

if [ -f "scripts/setup-terraform-backend.sh" ]; then
    check_passed "Backend setup script exists"
else
    check_warning "Backend setup script not found"
fi

echo ""
echo "📊 Validation Summary"
echo "===================="
echo -e "Total Checks: ${BLUE}$CHECKS${NC}"
echo -e "Passed: ${GREEN}$((CHECKS - WARNINGS - ERRORS))${NC}"
echo -e "Warnings: ${YELLOW}$WARNINGS${NC}"
echo -e "Errors: ${RED}$ERRORS${NC}"

if [ $ERRORS -gt 0 ]; then
    echo ""
    echo -e "${RED}❌ Configuration has errors that must be fixed before deployment${NC}"
    exit 1
elif [ $WARNINGS -gt 0 ]; then
    echo ""
    echo -e "${YELLOW}⚠️  Configuration has warnings - review recommended${NC}"
    exit 0
else
    echo ""
    echo -e "${GREEN}✅ Configuration validation passed! Ready for deployment${NC}"
    exit 0
fi
