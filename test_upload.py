#!/usr/bin/env python3
"""
Simple upload test to verify permissions are working
Run this after role assignment propagation (5-15 minutes)
"""

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient
from azure.storage.filedatalake import DataLakeServiceClient
import datetime

def test_upload():
    """Test just the upload functionality"""
    print("🧪 Testing Upload Permissions...")
    
    storage_account_name = "stbasichealthdev20250716"
    credential = DefaultAzureCredential()
    
    # Create sample content
    timestamp = datetime.datetime.now().isoformat()
    sample_content = f"""# Upload Test - {timestamp}

This file was uploaded to test the permission propagation.
If you can see this file in Azure Storage, uploads are working correctly!

Generated at: {timestamp}
Status: Upload permissions are active ✅
"""
    
    # Try Data Lake upload
    try:
        datalake_client = DataLakeServiceClient(
            account_url=f'https://{storage_account_name}.dfs.core.windows.net',
            credential=credential
        )
        
        filesystem_client = datalake_client.get_file_system_client("datalake")
        file_client = filesystem_client.get_file_client("raw/test-documents/upload-test.md")
        file_client.upload_data(sample_content.encode('utf-8'), overwrite=True)
        
        properties = file_client.get_file_properties()
        print(f"✅ Upload successful to Data Lake!")
        print(f"   File: raw/test-documents/upload-test.md")
        print(f"   Size: {properties.size} bytes")
        return True
        
    except Exception as e:
        if "AuthorizationPermissionMismatch" in str(e):
            print(f"⏳ Permissions still propagating. Try again in a few minutes.")
            print(f"   This is normal and expected after role assignment.")
        else:
            print(f"❌ Upload failed: {e}")
        return False

if __name__ == "__main__":
    test_upload()
