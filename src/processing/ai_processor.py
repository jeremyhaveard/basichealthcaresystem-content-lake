"""
AI Processing Module for Content Lake
Handles AI-powered analysis of ingested content using Azure Cognitive Services
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import json
import base64
import io

# Note: These imports require pip install of azure packages
try:
    from azure.ai.textanalytics import TextAnalyticsClient
    from azure.cognitiveservices.vision.computervision import ComputerVisionClient
    from azure.ai.formrecognizer import DocumentAnalysisClient
    from azure.cognitiveservices.speech import SpeechConfig, AudioDataStream, AudioConfig
    from azure.core.credentials import AzureKeyCredential
    from azure.cognitiveservices.vision.computervision.models import OperationStatusCodes
except ImportError:
    # Handle missing dependencies gracefully
    logging.warning("Azure Cognitive Services SDKs not installed. Install with: pip install -r requirements.txt")

from config import get_config


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextAnalyzer:
    """Text analysis using Azure Text Analytics"""
    
    def __init__(self):
        self.config = get_config()
        self.cognitive_config = self.config.get_cognitive_services_config()
        
        self.client = TextAnalyticsClient(
            endpoint=self.cognitive_config.endpoints['text_analytics'],
            credential=AzureKeyCredential(self.cognitive_config.keys['text_analytics'])
        )
    
    async def analyze_text(self, text: str, language: str = "en") -> Dict[str, Any]:
        """Comprehensive text analysis"""
        try:
            results = {}
            
            # Sentiment analysis
            sentiment_result = self.client.analyze_sentiment(documents=[text], language=language)[0]
            results['sentiment'] = {
                'overall_sentiment': sentiment_result.sentiment,
                'confidence_scores': {
                    'positive': sentiment_result.confidence_scores.positive,
                    'neutral': sentiment_result.confidence_scores.neutral,
                    'negative': sentiment_result.confidence_scores.negative
                }
            }
            
            # Key phrase extraction
            key_phrases_result = self.client.extract_key_phrases(documents=[text], language=language)[0]
            results['key_phrases'] = key_phrases_result.key_phrases
            
            # Named entity recognition
            entities_result = self.client.recognize_entities(documents=[text], language=language)[0]
            results['entities'] = [
                {
                    'text': entity.text,
                    'category': entity.category,
                    'subcategory': entity.subcategory,
                    'confidence_score': entity.confidence_score
                }
                for entity in entities_result.entities
            ]
            
            # Language detection
            language_result = self.client.detect_language(documents=[text])[0]
            results['detected_language'] = {
                'primary_language': language_result.primary_language.name,
                'iso6391_name': language_result.primary_language.iso6391_name,
                'confidence_score': language_result.primary_language.confidence_score
            }
            
            # PII detection
            pii_result = self.client.recognize_pii_entities(documents=[text], language=language)[0]
            results['pii_entities'] = [
                {
                    'text': entity.text,
                    'category': entity.category,
                    'subcategory': entity.subcategory,
                    'confidence_score': entity.confidence_score
                }
                for entity in pii_result.entities
            ]
            
            results['analysis_timestamp'] = datetime.utcnow().isoformat()
            results['text_length'] = len(text)
            
            logger.info(f"Text analysis completed for {len(text)} characters")
            return results
            
        except Exception as e:
            logger.error(f"Error in text analysis: {str(e)}")
            raise


class ImageAnalyzer:
    """Image analysis using Azure Computer Vision"""
    
    def __init__(self):
        self.config = get_config()
        self.cognitive_config = self.config.get_cognitive_services_config()
        
        self.client = ComputerVisionClient(
            endpoint=self.cognitive_config.endpoints['computer_vision'],
            credentials=AzureKeyCredential(self.cognitive_config.keys['computer_vision'])
        )
    
    async def analyze_image(self, image_url: str = None, image_data: bytes = None) -> Dict[str, Any]:
        """Comprehensive image analysis"""
        try:
            results = {}
            
            # Image description and tags
            if image_url:
                description_result = self.client.describe_image(image_url)
                tags_result = self.client.tag_image(image_url)
                objects_result = self.client.detect_objects(image_url)
                brands_result = self.client.detect_brands(image_url)
                faces_result = self.client.detect_faces(image_url)
            else:
                description_result = self.client.describe_image_in_stream(io.BytesIO(image_data))
                tags_result = self.client.tag_image_in_stream(io.BytesIO(image_data))
                objects_result = self.client.detect_objects_in_stream(io.BytesIO(image_data))
                brands_result = self.client.detect_brands_in_stream(io.BytesIO(image_data))
                faces_result = self.client.detect_faces_in_stream(io.BytesIO(image_data))
            
            # Process description
            results['description'] = {
                'captions': [
                    {
                        'text': caption.text,
                        'confidence': caption.confidence
                    }
                    for caption in description_result.captions
                ]
            }
            
            # Process tags
            results['tags'] = [
                {
                    'name': tag.name,
                    'confidence': tag.confidence
                }
                for tag in tags_result.tags
            ]
            
            # Process objects
            results['objects'] = [
                {
                    'object_property': obj.object_property,
                    'confidence': obj.confidence,
                    'rectangle': {
                        'x': obj.rectangle.x,
                        'y': obj.rectangle.y,
                        'w': obj.rectangle.w,
                        'h': obj.rectangle.h
                    }
                }
                for obj in objects_result.objects
            ]
            
            # Process brands
            results['brands'] = [
                {
                    'name': brand.name,
                    'confidence': brand.confidence,
                    'rectangle': {
                        'x': brand.rectangle.x,
                        'y': brand.rectangle.y,
                        'w': brand.rectangle.w,
                        'h': brand.rectangle.h
                    }
                }
                for brand in brands_result.brands
            ]
            
            # Process faces
            results['faces'] = [
                {
                    'age': face.age,
                    'gender': face.gender.value if hasattr(face.gender, 'value') else str(face.gender),
                    'face_rectangle': {
                        'left': face.face_rectangle.left,
                        'top': face.face_rectangle.top,
                        'width': face.face_rectangle.width,
                        'height': face.face_rectangle.height
                    }
                }
                for face in faces_result.faces
            ]
            
            results['analysis_timestamp'] = datetime.utcnow().isoformat()
            
            logger.info("Image analysis completed")
            return results
            
        except Exception as e:
            logger.error(f"Error in image analysis: {str(e)}")
            raise
    
    async def extract_text_from_image(self, image_url: str = None, image_data: bytes = None) -> Dict[str, Any]:
        """Extract text from images using OCR"""
        try:
            if image_url:
                ocr_result = self.client.read(image_url, raw=True)
            else:
                ocr_result = self.client.read_in_stream(io.BytesIO(image_data), raw=True)
            
            # Get operation ID from response headers
            operation_id = ocr_result.headers["Operation-Location"].split("/")[-1]
            
            # Wait for operation to complete
            while True:
                read_result = self.client.get_read_result(operation_id)
                if read_result.status not in ['notStarted', 'running']:
                    break
                await asyncio.sleep(1)
            
            results = {
                'text_blocks': [],
                'extracted_text': ''
            }
            
            if read_result.status == OperationStatusCodes.succeeded:
                for text_result in read_result.analyze_result.read_results:
                    for line in text_result.lines:
                        results['text_blocks'].append({
                            'text': line.text,
                            'bounding_box': line.bounding_box,
                            'confidence': getattr(line, 'confidence', None)
                        })
                        results['extracted_text'] += line.text + '\n'
            
            results['analysis_timestamp'] = datetime.utcnow().isoformat()
            
            logger.info(f"OCR completed, extracted {len(results['extracted_text'])} characters")
            return results
            
        except Exception as e:
            logger.error(f"Error in OCR: {str(e)}")
            raise


class DocumentAnalyzer:
    """Document analysis using Azure Form Recognizer"""
    
    def __init__(self):
        self.config = get_config()
        self.cognitive_config = self.config.get_cognitive_services_config()
        
        self.client = DocumentAnalysisClient(
            endpoint=self.cognitive_config.endpoints['form_recognizer'],
            credential=AzureKeyCredential(self.cognitive_config.keys['form_recognizer'])
        )
    
    async def analyze_document(self, document_url: str = None, document_data: bytes = None) -> Dict[str, Any]:
        """Analyze documents for structure and content"""
        try:
            if document_url:
                poller = self.client.begin_analyze_document_from_url(
                    "prebuilt-document", document_url
                )
            else:
                poller = self.client.begin_analyze_document(
                    "prebuilt-document", document_data
                )
            
            result = poller.result()
            
            analysis_results = {
                'pages': [],
                'tables': [],
                'key_value_pairs': [],
                'entities': [],
                'content': result.content
            }
            
            # Process pages
            for page in result.pages:
                page_data = {
                    'page_number': page.page_number,
                    'width': page.width,
                    'height': page.height,
                    'unit': page.unit,
                    'lines': [
                        {
                            'content': line.content,
                            'bounding_box': line.polygon
                        }
                        for line in page.lines
                    ]
                }
                analysis_results['pages'].append(page_data)
            
            # Process tables
            for table in result.tables:
                table_data = {
                    'row_count': table.row_count,
                    'column_count': table.column_count,
                    'cells': [
                        {
                            'content': cell.content,
                            'row_index': cell.row_index,
                            'column_index': cell.column_index,
                            'row_span': cell.row_span,
                            'column_span': cell.column_span
                        }
                        for cell in table.cells
                    ]
                }
                analysis_results['tables'].append(table_data)
            
            # Process key-value pairs
            for kv_pair in result.key_value_pairs:
                if kv_pair.key and kv_pair.value:
                    analysis_results['key_value_pairs'].append({
                        'key': kv_pair.key.content,
                        'value': kv_pair.value.content,
                        'confidence': kv_pair.confidence
                    })
            
            analysis_results['analysis_timestamp'] = datetime.utcnow().isoformat()
            
            logger.info("Document analysis completed")
            return analysis_results
            
        except Exception as e:
            logger.error(f"Error in document analysis: {str(e)}")
            raise


class ContentProcessor:
    """Main content processing orchestrator"""
    
    def __init__(self):
        self.text_analyzer = TextAnalyzer()
        self.image_analyzer = ImageAnalyzer()
        self.document_analyzer = DocumentAnalyzer()
    
    async def process_content(self, content_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Process content based on its type"""
        try:
            content_type = content_metadata.get('mime_type', '')
            file_extension = content_metadata.get('file_extension', '')
            
            processing_results = {
                'content_id': content_metadata.get('file_hash'),
                'content_type': content_type,
                'processing_timestamp': datetime.utcnow().isoformat(),
                'analysis_results': {}
            }
            
            # Text content processing
            if content_metadata.get('text_content'):
                text_results = await self.text_analyzer.analyze_text(
                    content_metadata['text_content']
                )
                processing_results['analysis_results']['text_analysis'] = text_results
            
            # Image processing
            if content_type and content_type.startswith('image/'):
                # For now, we'll assume image_url is provided
                # In a real implementation, you'd retrieve the image from storage
                image_url = content_metadata.get('storage_url')
                if image_url:
                    image_results = await self.image_analyzer.analyze_image(image_url=image_url)
                    processing_results['analysis_results']['image_analysis'] = image_results
                    
                    # Extract text from image
                    ocr_results = await self.image_analyzer.extract_text_from_image(image_url=image_url)
                    processing_results['analysis_results']['ocr_analysis'] = ocr_results
            
            # Document processing
            if file_extension in ['.pdf', '.docx', '.doc']:
                document_url = content_metadata.get('storage_url')
                if document_url:
                    doc_results = await self.document_analyzer.analyze_document(document_url=document_url)
                    processing_results['analysis_results']['document_analysis'] = doc_results
            
            # Calculate processing summary
            processing_results['summary'] = self._generate_processing_summary(processing_results)
            
            logger.info(f"Content processing completed for {content_metadata.get('file_name')}")
            return processing_results
            
        except Exception as e:
            logger.error(f"Error processing content: {str(e)}")
            raise
    
    def _generate_processing_summary(self, processing_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a summary of processing results"""
        summary = {
            'processed_components': list(processing_results['analysis_results'].keys()),
            'total_analysis_count': len(processing_results['analysis_results']),
            'has_text_analysis': 'text_analysis' in processing_results['analysis_results'],
            'has_image_analysis': 'image_analysis' in processing_results['analysis_results'],
            'has_document_analysis': 'document_analysis' in processing_results['analysis_results'],
            'has_ocr_analysis': 'ocr_analysis' in processing_results['analysis_results']
        }
        
        # Extract key insights
        insights = []
        
        if 'text_analysis' in processing_results['analysis_results']:
            text_analysis = processing_results['analysis_results']['text_analysis']
            insights.append(f"Sentiment: {text_analysis.get('sentiment', {}).get('overall_sentiment', 'unknown')}")
            insights.append(f"Key phrases: {len(text_analysis.get('key_phrases', []))}")
            insights.append(f"Entities: {len(text_analysis.get('entities', []))}")
        
        if 'image_analysis' in processing_results['analysis_results']:
            image_analysis = processing_results['analysis_results']['image_analysis']
            insights.append(f"Objects detected: {len(image_analysis.get('objects', []))}")
            insights.append(f"Faces detected: {len(image_analysis.get('faces', []))}")
        
        summary['key_insights'] = insights
        return summary


# Example usage
async def main():
    """Example usage of the AI processing system"""
    processor = ContentProcessor()
    
    # Example content metadata (would come from ingestion system)
    content_metadata = {
        'file_hash': 'example123',
        'file_name': 'sample_document.pdf',
        'mime_type': 'application/pdf',
        'file_extension': '.pdf',
        'text_content': 'This is a sample document with some text content for analysis.',
        'storage_url': 'https://example.blob.core.windows.net/container/file.pdf'
    }
    
    results = await processor.process_content(content_metadata)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
