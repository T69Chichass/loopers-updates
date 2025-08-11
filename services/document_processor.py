import os
import logging
import time
import requests
import tempfile
from typing import List, Dict, Any, Optional
from pathlib import Path
import PyPDF2
from docx import Document
import email
from email import policy
from bs4 import BeautifulSoup
import re

from models.request_models import DocumentData, DocumentSection, DocumentMetadata
from services.embedding_service import EmbeddingService
from config.settings import Settings

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Document processing service for PDFs, DOCX, and email documents"""
    
    def __init__(self):
        self.settings = Settings()
        self.embedding_service = EmbeddingService()
        self.temp_dir = Path(self.settings.temp_dir)
        self.temp_dir.mkdir(exist_ok=True)
    
    async def initialize(self):
        """Initialize the document processor"""
        logger.info("Initializing document processor...")
        await self.embedding_service.initialize()
        logger.info("Document processor initialized successfully")
    
    async def process_document(self, document_url: str) -> DocumentData:
        """
        Process a document from URL and return structured data
        
        Args:
            document_url: URL to the document
            
        Returns:
            DocumentData: Processed document with sections and embeddings
        """
        start_time = time.time()
        
        try:
            logger.info(f"Processing document from URL: {document_url}")
            
            # Download document
            file_path = await self._download_document(document_url)
            
            # Extract text and sections
            sections = await self._extract_sections(file_path)
            
            # Generate embeddings
            embeddings = await self._generate_embeddings(sections)
            
            # Create FAISS index
            faiss_index = await self._create_faiss_index(embeddings)
            
            # Create metadata
            metadata = self._create_metadata(
                file_path=file_path,
                sections_count=len(sections),
                processing_time=time.time() - start_time
            )
            
            # Clean up temporary file
            self._cleanup_temp_file(file_path)
            
            document_data = DocumentData(
                sections=sections,
                embeddings=embeddings,
                metadata=metadata,
                faiss_index=faiss_index
            )
            
            logger.info(f"Document processed successfully: {len(sections)} sections extracted")
            return document_data
            
        except Exception as e:
            logger.error(f"Error processing document: {str(e)}")
            raise
    
    async def _download_document(self, url: str) -> str:
        """Download document from URL to temporary file"""
        try:
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Get file extension from URL or content-type
            content_type = response.headers.get('content-type', '')
            if 'pdf' in content_type:
                extension = '.pdf'
            elif 'docx' in content_type or 'word' in content_type:
                extension = '.docx'
            elif 'email' in content_type or 'message' in content_type:
                extension = '.eml'
            else:
                extension = '.txt'
            
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(
                delete=False,
                suffix=extension,
                dir=self.temp_dir
            )
            
            # Write content to file
            for chunk in response.iter_content(chunk_size=8192):
                temp_file.write(chunk)
            
            temp_file.close()
            logger.info(f"Document downloaded to: {temp_file.name}")
            return temp_file.name
            
        except Exception as e:
            logger.error(f"Error downloading document: {str(e)}")
            raise
    
    async def _extract_sections(self, file_path: str) -> List[DocumentSection]:
        """Extract sections from document based on file type"""
        file_extension = Path(file_path).suffix.lower()
        
        if file_extension == '.pdf':
            return await self._extract_pdf_sections(file_path)
        elif file_extension == '.docx':
            return await self._extract_docx_sections(file_path)
        elif file_extension == '.eml':
            return await self._extract_email_sections(file_path)
        else:
            return await self._extract_text_sections(file_path)
    
    async def _extract_pdf_sections(self, file_path: str) -> List[DocumentSection]:
        """Extract sections from PDF document"""
        sections = []
        section_id = 0
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    text = page.extract_text()
                    
                    if text.strip():
                        # Split text into sections based on headers
                        page_sections = self._split_text_into_sections(text, page_num)
                        
                        for section_text in page_sections:
                            if section_text.strip():
                                section = DocumentSection(
                                    id=f"pdf_{section_id}",
                                    content=section_text.strip(),
                                    page_number=page_num,
                                    section_type="body",
                                    confidence=0.9,
                                    metadata={
                                        "source": "pdf",
                                        "page": page_num,
                                        "section_id": section_id
                                    }
                                )
                                sections.append(section)
                                section_id += 1
                
                logger.info(f"Extracted {len(sections)} sections from PDF")
                return sections
                
        except Exception as e:
            logger.error(f"Error extracting PDF sections: {str(e)}")
            raise
    
    async def _extract_docx_sections(self, file_path: str) -> List[DocumentSection]:
        """Extract sections from DOCX document"""
        sections = []
        section_id = 0
        
        try:
            doc = Document(file_path)
            
            for paragraph in doc.paragraphs:
                text = paragraph.text.strip()
                if text:
                    # Determine section type based on formatting
                    section_type = "body"
                    if paragraph.style.name.startswith('Heading'):
                        section_type = "header"
                    
                    section = DocumentSection(
                        id=f"docx_{section_id}",
                        content=text,
                        page_number=1,  # DOCX doesn't have explicit page numbers
                        section_type=section_type,
                        confidence=0.95,
                        metadata={
                            "source": "docx",
                            "style": paragraph.style.name,
                            "section_id": section_id
                        }
                    )
                    sections.append(section)
                    section_id += 1
            
            logger.info(f"Extracted {len(sections)} sections from DOCX")
            return sections
            
        except Exception as e:
            logger.error(f"Error extracting DOCX sections: {str(e)}")
            raise
    
    async def _extract_email_sections(self, file_path: str) -> List[DocumentSection]:
        """Extract sections from email document"""
        sections = []
        section_id = 0
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                email_content = file.read()
            
            # Parse email
            msg = email.message_from_string(email_content, policy=policy.default)
            
            # Extract headers
            headers = []
            for header, value in msg.items():
                headers.append(f"{header}: {value}")
            
            if headers:
                section = DocumentSection(
                    id=f"email_{section_id}",
                    content="\n".join(headers),
                    page_number=1,
                    section_type="header",
                    confidence=0.9,
                    metadata={
                        "source": "email",
                        "section_type": "headers",
                        "section_id": section_id
                    }
                )
                sections.append(section)
                section_id += 1
            
            # Extract body
            body = self._extract_email_body(msg)
            if body.strip():
                section = DocumentSection(
                    id=f"email_{section_id}",
                    content=body.strip(),
                    page_number=1,
                    section_type="body",
                    confidence=0.9,
                    metadata={
                        "source": "email",
                        "section_type": "body",
                        "section_id": section_id
                    }
                )
                sections.append(section)
                section_id += 1
            
            logger.info(f"Extracted {len(sections)} sections from email")
            return sections
            
        except Exception as e:
            logger.error(f"Error extracting email sections: {str(e)}")
            raise
    
    async def _extract_text_sections(self, file_path: str) -> List[DocumentSection]:
        """Extract sections from plain text document"""
        sections = []
        section_id = 0
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Split content into sections
            text_sections = self._split_text_into_sections(content, 1)
            
            for section_text in text_sections:
                if section_text.strip():
                    section = DocumentSection(
                        id=f"text_{section_id}",
                        content=section_text.strip(),
                        page_number=1,
                        section_type="body",
                        confidence=0.9,
                        metadata={
                            "source": "text",
                            "section_id": section_id
                        }
                    )
                    sections.append(section)
                    section_id += 1
            
            logger.info(f"Extracted {len(sections)} sections from text file")
            return sections
            
        except Exception as e:
            logger.error(f"Error extracting text sections: {str(e)}")
            raise
    
    def _split_text_into_sections(self, text: str, page_num: int) -> List[str]:
        """Split text into logical sections with better chunking"""
        # First, try to split by meaningful headers
        section_patterns = [
            r'\n\s*(?:Section|Clause|Article|Chapter|Part)\s+\d+[.:]?\s*',
            r'\n\s*\d+\.\s+[A-Z][^.]*\n',
            r'\n\s*[A-Z][A-Z\s]{3,}\n',
            r'\n\s*[A-Z][^.]*:\n',
            r'\n\s*(?:DEFINITIONS?|EXCLUSIONS?|BENEFITS?|CLAIMS?|PROCEDURES?|COVERAGE|LIMITS?|WAITING PERIODS?|PRE-EXISTING|MATERNITY|DENTAL|AMBULANCE|HOSPITALIZATION|DAYCARE|DOMICILIARY)\s*:?\s*\n',
            r'\n\s*\d+\.\s*[A-Z][^.]*[.:]\s*\n'
        ]
        
        combined_pattern = '|'.join(section_patterns)
        sections = re.split(combined_pattern, text, flags=re.IGNORECASE)
        
        # Filter out empty sections and clean up
        cleaned_sections = []
        for section in sections:
            cleaned = section.strip()
            if cleaned and len(cleaned) > 20:  # Increased minimum section length
                cleaned_sections.append(cleaned)
        
        # If we have too many small sections, merge them into larger chunks
        if len(cleaned_sections) > 50:
            merged_sections = []
            current_chunk = ""
            chunk_size = 0
            
            for section in cleaned_sections:
                if chunk_size + len(section) <= self.settings.max_chunk_size:
                    current_chunk += "\n\n" + section if current_chunk else section
                    chunk_size += len(section)
                else:
                    if current_chunk:
                        merged_sections.append(current_chunk)
                    current_chunk = section
                    chunk_size = len(section)
            
            if current_chunk:
                merged_sections.append(current_chunk)
            
            return merged_sections
        
        return cleaned_sections
    
    def _extract_email_body(self, msg) -> str:
        """Extract email body content"""
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body += part.get_content()
                elif part.get_content_type() == "text/html":
                    # Convert HTML to text
                    html_content = part.get_content()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    body += soup.get_text()
        else:
            if msg.get_content_type() == "text/plain":
                body = msg.get_content()
            elif msg.get_content_type() == "text/html":
                html_content = msg.get_content()
                soup = BeautifulSoup(html_content, 'html.parser')
                body = soup.get_text()
        
        return body
    
    async def _generate_embeddings(self, sections: List[DocumentSection]) -> List[List[float]]:
        """Generate embeddings for document sections"""
        try:
            texts = [section.content for section in sections]
            embeddings = await self.embedding_service.generate_embeddings(texts)
            logger.info(f"Generated embeddings for {len(sections)} sections")
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
    
    async def _create_faiss_index(self, embeddings: List[List[float]]):
        """Create FAISS index for similarity search"""
        try:
            faiss_index = await self.embedding_service.create_faiss_index(embeddings)
            logger.info("FAISS index created successfully")
            return faiss_index
        except Exception as e:
            logger.error(f"Error creating FAISS index: {str(e)}")
            raise
    
    def _create_metadata(self, file_path: str, sections_count: int, processing_time: float) -> DocumentMetadata:
        """Create document metadata"""
        file_path_obj = Path(file_path)
        
        return DocumentMetadata(
            filename=file_path_obj.name,
            file_size=file_path_obj.stat().st_size if file_path_obj.exists() else 0,
            file_type=file_path_obj.suffix.lower().lstrip('.'),
            pages_processed=1,  # Will be updated based on actual processing
            sections_extracted=sections_count,
            embedding_dimensions=self.settings.embedding_dimension,
            processing_time=processing_time
        )
    
    def _cleanup_temp_file(self, file_path: str):
        """Clean up temporary file"""
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
                logger.info(f"Cleaned up temporary file: {file_path}")
        except Exception as e:
            logger.warning(f"Could not clean up temporary file {file_path}: {str(e)}")
