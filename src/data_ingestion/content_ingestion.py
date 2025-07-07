"""
Data Ingestion Module for AI Content Lake
Handles ingestion of various content types from multiple sources
"""

import os
import asyncio
import logging
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from pathlib import Path
import hashlib
import mimetypes

from azure.storage.blob import BlobServiceClient
from azure.storage.filedatalake import DataLakeServiceClient
from azure.eventhub.aio import EventHubProducerClient
from azure.eventhub import EventData
import pandas as pd
from PIL import Image
import PyPDF2
from docx import Document

from config import get_config


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContentProcessor:
    """Base class for content processing"""
    
    def __init__(self):
        self.config = get_config()
        self.storage_config = self.config.get_storage_config()
        
        # Initialize storage clients
        self.blob_client = BlobServiceClient(
            account_url=f"https://{self.storage_config.account_name}.blob.core.windows.net",
            credential=self.storage_config.account_key
        )
        
        self.datalake_client = DataLakeServiceClient(
            account_url=self.storage_config.data_lake_endpoint,
            credential=self.storage_config.account_key
        )
        
        # Initialize Event Hub client for real-time events
        self.event_hub_config = self.config.get_event_hub_config()
        
    async def _send_event(self, event_data: Dict[str, Any]):
        """Send event to Event Hub"""
        async with EventHubProducerClient.from_connection_string(
            self.event_hub_config.connection_string,
            eventhub_name=self.event_hub_config.hub_name
        ) as producer:
            event_data_batch = await producer.create_batch()
            event_data_batch.add(EventData(str(event_data)))
            await producer.send_batch(event_data_batch)
    
    def _generate_file_hash(self, file_path: str) -> str:
        """Generate SHA256 hash for file deduplication"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def _get_file_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract file metadata"""
        file_stat = os.stat(file_path)
        file_name = os.path.basename(file_path)
        file_ext = os.path.splitext(file_name)[1].lower()
        mime_type, _ = mimetypes.guess_type(file_path)
        
        return {
            "file_name": file_name,
            "file_path": file_path,
            "file_extension": file_ext,
            "file_size": file_stat.st_size,
            "mime_type": mime_type,
            "created_date": datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
            "modified_date": datetime.fromtimestamp(file_stat.st_mtime).isoformat(),
            "file_hash": self._generate_file_hash(file_path),
            "ingestion_timestamp": datetime.utcnow().isoformat()
        }


class DocumentIngestion(ContentProcessor):
    """Handle document ingestion (PDF, Word, Excel, etc.)"""
    
    SUPPORTED_FORMATS = {
        '.pdf': 'pdf',
        '.docx': 'word',
        '.doc': 'word',
        '.xlsx': 'excel',
        '.xls': 'excel',
        '.csv': 'csv',
        '.txt': 'text',
        '.json': 'json'
    }
    
    async def process_document(self, file_path: str, target_folder: str = "raw/documents") -> Dict[str, Any]:
        """Process and ingest a document"""
        try:
            metadata = self._get_file_metadata(file_path)
            file_ext = metadata['file_extension']
            
            if file_ext not in self.SUPPORTED_FORMATS:
                raise ValueError(f"Unsupported file format: {file_ext}")
            
            # Extract text content based on file type
            text_content = self._extract_text_content(file_path, file_ext)
            metadata['text_content'] = text_content
            metadata['content_length'] = len(text_content)
            
            # Upload to data lake
            target_path = f"{target_folder}/{metadata['file_hash']}/{metadata['file_name']}"
            await self._upload_to_datalake(file_path, target_path, metadata)
            
            # Send processing event
            event_data = {
                "event_type": "document_ingested",
                "file_path": target_path,
                "metadata": metadata,
                "timestamp": datetime.utcnow().isoformat()
            }
            await self._send_event(event_data)
            
            logger.info(f"Successfully processed document: {metadata['file_name']}")
            return metadata
            
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {str(e)}")
            raise
    
    def _extract_text_content(self, file_path: str, file_ext: str) -> str:
        """Extract text content from various document formats"""
        try:
            if file_ext == '.pdf':
                return self._extract_pdf_text(file_path)
            elif file_ext in ['.docx', '.doc']:
                return self._extract_word_text(file_path)
            elif file_ext in ['.xlsx', '.xls']:
                return self._extract_excel_text(file_path)
            elif file_ext == '.csv':
                return self._extract_csv_text(file_path)
            elif file_ext == '.txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            elif file_ext == '.json':
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                return ""
        except Exception as e:
            logger.warning(f"Could not extract text from {file_path}: {str(e)}")
            return ""
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF"""
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text
    
    def _extract_word_text(self, file_path: str) -> str:
        """Extract text from Word document"""
        doc = Document(file_path)
        text = []
        for paragraph in doc.paragraphs:
            text.append(paragraph.text)
        return "\n".join(text)
    
    def _extract_excel_text(self, file_path: str) -> str:
        """Extract text from Excel file"""
        df = pd.read_excel(file_path)
        return df.to_string()
    
    def _extract_csv_text(self, file_path: str) -> str:
        """Extract text from CSV file"""
        df = pd.read_csv(file_path)
        return df.to_string()
    
    async def _upload_to_datalake(self, local_path: str, target_path: str, metadata: Dict[str, Any]):
        """Upload file to data lake with metadata"""
        filesystem_client = self.datalake_client.get_file_system_client(
            file_system=self.storage_config.filesystem_name
        )
        
        # Upload file
        with open(local_path, 'rb') as data:
            file_client = filesystem_client.create_file(target_path)
            file_client.upload_data(data.read(), overwrite=True)
            
            # Set metadata
            file_client.set_metadata(metadata)


class ImageIngestion(ContentProcessor):
    """Handle image ingestion and processing"""
    
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif'}
    
    async def process_image(self, file_path: str, target_folder: str = "raw/images") -> Dict[str, Any]:
        """Process and ingest an image"""
        try:
            metadata = self._get_file_metadata(file_path)
            file_ext = metadata['file_extension']
            
            if file_ext not in self.SUPPORTED_FORMATS:
                raise ValueError(f"Unsupported image format: {file_ext}")
            
            # Extract image properties
            image_properties = self._extract_image_properties(file_path)
            metadata.update(image_properties)
            
            # Upload to data lake
            target_path = f"{target_folder}/{metadata['file_hash']}/{metadata['file_name']}"
            await self._upload_to_datalake(file_path, target_path, metadata)
            
            # Send processing event
            event_data = {
                "event_type": "image_ingested",
                "file_path": target_path,
                "metadata": metadata,
                "timestamp": datetime.utcnow().isoformat()
            }
            await self._send_event(event_data)
            
            logger.info(f"Successfully processed image: {metadata['file_name']}")
            return metadata
            
        except Exception as e:
            logger.error(f"Error processing image {file_path}: {str(e)}")
            raise
    
    def _extract_image_properties(self, file_path: str) -> Dict[str, Any]:
        """Extract image properties"""
        try:
            with Image.open(file_path) as img:
                return {
                    "image_width": img.width,
                    "image_height": img.height,
                    "image_mode": img.mode,
                    "image_format": img.format,
                    "has_transparency": img.mode in ('RGBA', 'LA') or 'transparency' in img.info
                }
        except Exception as e:
            logger.warning(f"Could not extract image properties from {file_path}: {str(e)}")
            return {}


class VideoIngestion(ContentProcessor):
    """Handle video ingestion (basic metadata extraction)"""
    
    SUPPORTED_FORMATS = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm'}
    
    async def process_video(self, file_path: str, target_folder: str = "raw/videos") -> Dict[str, Any]:
        """Process and ingest a video"""
        try:
            metadata = self._get_file_metadata(file_path)
            file_ext = metadata['file_extension']
            
            if file_ext not in self.SUPPORTED_FORMATS:
                raise ValueError(f"Unsupported video format: {file_ext}")
            
            # Upload to data lake
            target_path = f"{target_folder}/{metadata['file_hash']}/{metadata['file_name']}"
            await self._upload_to_datalake(file_path, target_path, metadata)
            
            # Send processing event
            event_data = {
                "event_type": "video_ingested",
                "file_path": target_path,
                "metadata": metadata,
                "timestamp": datetime.utcnow().isoformat()
            }
            await self._send_event(event_data)
            
            logger.info(f"Successfully processed video: {metadata['file_name']}")
            return metadata
            
        except Exception as e:
            logger.error(f"Error processing video {file_path}: {str(e)}")
            raise


class ContentLakeIngestion:
    """Main ingestion orchestrator"""
    
    def __init__(self):
        self.document_processor = DocumentIngestion()
        self.image_processor = ImageIngestion()
        self.video_processor = VideoIngestion()
    
    async def ingest_content(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """Ingest multiple content files"""
        results = []
        
        for file_path in file_paths:
            try:
                file_ext = os.path.splitext(file_path)[1].lower()
                
                if file_ext in DocumentIngestion.SUPPORTED_FORMATS:
                    result = await self.document_processor.process_document(file_path)
                elif file_ext in ImageIngestion.SUPPORTED_FORMATS:
                    result = await self.image_processor.process_image(file_path)
                elif file_ext in VideoIngestion.SUPPORTED_FORMATS:
                    result = await self.video_processor.process_video(file_path)
                else:
                    raise ValueError(f"Unsupported file format: {file_ext}")
                
                results.append(result)
                
            except Exception as e:
                logger.error(f"Failed to ingest {file_path}: {str(e)}")
                results.append({
                    "file_path": file_path,
                    "error": str(e),
                    "status": "failed"
                })
        
        return results
    
    async def ingest_directory(self, directory_path: str, recursive: bool = True) -> List[Dict[str, Any]]:
        """Ingest all supported files from a directory"""
        file_paths = []
        
        if recursive:
            for root, dirs, files in os.walk(directory_path):
                for file in files:
                    file_paths.append(os.path.join(root, file))
        else:
            file_paths = [
                os.path.join(directory_path, f) 
                for f in os.listdir(directory_path) 
                if os.path.isfile(os.path.join(directory_path, f))
            ]
        
        return await self.ingest_content(file_paths)


# Example usage
async def main():
    """Example usage of the ingestion system"""
    ingestion = ContentLakeIngestion()
    
    # Ingest specific files
    files = [
        "sample_document.pdf",
        "sample_image.jpg",
        "sample_data.csv"
    ]
    
    results = await ingestion.ingest_content(files)
    print(f"Ingested {len(results)} files")
    
    # Ingest entire directory
    # results = await ingestion.ingest_directory("/path/to/content/directory")


if __name__ == "__main__":
    asyncio.run(main())
