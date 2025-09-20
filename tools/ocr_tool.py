import os
import logging
from typing import Optional
import base64
import io
from PIL import Image
import pytesseract
import fitz  # PyMuPDF
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OCRTool:
    """OCR tool for extracting text from PDF and image files"""
    
    def __init__(self, use_google_vision: bool = True):
        """Initialize OCR tool
        
        Args:
            use_google_vision: Whether to use Google Vision API (requires setup)
        """
        self.use_google_vision = use_google_vision
        self._setup_google_vision() if use_google_vision else None
        self._setup_tesseract()
    
    def _setup_google_vision(self):
        """Setup Google Vision API client"""
        try:
            from google.cloud import vision
            self.vision_client = vision.ImageAnnotatorClient()
            logger.info("Google Vision API client initialized")
        except ImportError:
            logger.warning("Google Vision API not available. Install google-cloud-vision")
            self.use_google_vision = False
        except Exception as e:
            logger.error(f"Failed to initialize Google Vision API: {str(e)}")
            self.use_google_vision = False
    
    def _setup_tesseract(self):
        """Setup Tesseract OCR"""
        try:
            # Try to find tesseract executable
            tesseract_cmd = pytesseract.pytesseract.tesseract_cmd
            if not os.path.exists(tesseract_cmd):
                # Common paths for different OS
                possible_paths = [
                    '/usr/bin/tesseract',
                    '/usr/local/bin/tesseract',
                    'C:\\Program Files\\Tesseract-OCR\\tesseract.exe',
                    'C:\\Program Files (x86)\\Tesseract-OCR\\tesseract.exe'
                ]
                
                for path in possible_paths:
                    if os.path.exists(path):
                        pytesseract.pytesseract.tesseract_cmd = path
                        break
            
            # Test tesseract
            pytesseract.get_tesseract_version()
            logger.info("Tesseract OCR initialized successfully")
            
        except Exception as e:
            logger.error(f"Tesseract setup failed: {str(e)}")
            logger.info("Please install Tesseract OCR: https://tesseract-ocr.github.io/tessdoc/Installation.html")
    
    async def extract_text(self, file_path: str) -> str:
        """Extract text from file (PDF or image)
        
        Args:
            file_path: Path to the file
            
        Returns:
            Extracted text
        """
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            file_extension = file_path.suffix.lower()
            
            if file_extension == '.pdf':
                return await self._extract_from_pdf(file_path)
            elif file_extension in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
                return await self._extract_from_image(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
                
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            raise
    
    async def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file"""
        try:
            # First try to extract text directly (for text-based PDFs)
            doc = fitz.open(str(file_path))
            extracted_text = ""
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                if text.strip():  # If text is found
                    extracted_text += text + "\n"
                else:  # If no text, use OCR on page image
                    page_image = self._pdf_page_to_image(page)
                    ocr_text = await self._ocr_image(page_image)
                    extracted_text += ocr_text + "\n"
            
            doc.close()
            
            if not extracted_text.strip():
                raise ValueError("No text could be extracted from PDF")
            
            return extracted_text.strip()
            
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {str(e)}")
            raise
    
    def _pdf_page_to_image(self, page) -> Image.Image:
        """Convert PDF page to PIL Image"""
        # Render page to image
        mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better OCR quality
        pix = page.get_pixmap(matrix=mat)
        img_data = pix.tobytes("ppm")
        
        # Convert to PIL Image
        img = Image.open(io.BytesIO(img_data))
        return img
    
    async def _extract_from_image(self, file_path: Path) -> str:
        """Extract text from image file"""
        try:
            image = Image.open(file_path)
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            text = await self._ocr_image(image)
            
            if not text.strip():
                raise ValueError("No text could be extracted from image")
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error processing image {file_path}: {str(e)}")
            raise
    
    async def _ocr_image(self, image: Image.Image) -> str:
        """Perform OCR on PIL Image"""
        if self.use_google_vision and hasattr(self, 'vision_client'):
            return await self._google_vision_ocr(image)
        else:
            return await self._tesseract_ocr(image)
    
    async def _google_vision_ocr(self, image: Image.Image) -> str:
        """Use Google Vision API for OCR"""
        try:
            # Convert PIL image to bytes
            img_buffer = io.BytesIO()
            image.save(img_buffer, format='PNG')
            img_bytes = img_buffer.getvalue()
            
            # Create Vision API image object
            from google.cloud import vision
            vision_image = vision.Image(content=img_bytes)
            
            # Perform text detection
            response = self.vision_client.text_detection(image=vision_image)
            texts = response.text_annotations
            
            if texts:
                return texts[0].description
            else:
                return ""
                
        except Exception as e:
            logger.error(f"Google Vision OCR failed: {str(e)}")
            # Fallback to Tesseract
            return await self._tesseract_ocr(image)
    
    async def _tesseract_ocr(self, image: Image.Image) -> str:
        """Use Tesseract for OCR"""
        try:
            # Configure Tesseract for better accuracy
            custom_config = r'--oem 3 --psm 6 -l eng+hin+kan'  # Support English, Hindi, Kannada
            
            # Preprocess image for better OCR
            processed_image = self._preprocess_image(image)
            
            text = pytesseract.image_to_string(processed_image, config=custom_config)
            return text
            
        except Exception as e:
            logger.error(f"Tesseract OCR failed: {str(e)}")
            # Basic OCR without custom config as fallback
            try:
                return pytesseract.image_to_string(image)
            except:
                return ""
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """Preprocess image for better OCR results"""
        try:
            # Convert to grayscale
            if image.mode != 'L':
                image = image.convert('L')
            
            # Resize if too small (improve OCR accuracy)
            width, height = image.size
            if width < 300 or height < 300:
                scale_factor = max(300/width, 300/height)
                new_size = (int(width * scale_factor), int(height * scale_factor))
                image = image.resize(new_size, Image.Resampling.LANCZOS)
            
            return image
            
        except Exception as e:
            logger.warning(f"Image preprocessing failed: {str(e)}")
            return image
    
    def get_supported_formats(self) -> list:
        """Get list of supported file formats"""
        return ['.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp']
    
    def validate_file(self, file_path: str) -> bool:
        """Validate if file can be processed"""
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                return False
            
            if file_path.suffix.lower() not in self.get_supported_formats():
                return False
            
            # Check file size (max 50MB)
            if file_path.stat().st_size > 50 * 1024 * 1024:
                logger.warning(f"File {file_path} is too large (>50MB)")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"File validation failed: {str(e)}")
            return False