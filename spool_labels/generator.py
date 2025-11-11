"""Core functionality for generating QR codes from spool data."""

import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import qrcode
from PIL import Image, ImageDraw, ImageFont
from qrcode.image.pil import PilImage

logger = logging.getLogger(__name__)


class SpoolDataReader:
    """Read and validate spool data from JSON files."""

    def __init__(self, file_path: Path):
        """Initialize reader with a file path.
        
        Args:
            file_path: Path to the JSON file containing spool data
        """
        self.file_path = file_path

    def read(self) -> List[Dict[str, Any]]:
        """Read spool data from JSON file.
        
        Returns:
            List of spool dictionaries
            
        Raises:
            FileNotFoundError: If the file does not exist
            json.JSONDecodeError: If the file contains invalid JSON
        """
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {self.file_path}")
        
        with open(self.file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            raise ValueError("JSON file must contain an array of spool objects")
        
        return data

    def validate_spools(self, spools: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Validate spool entries and filter out invalid ones.
        
        Args:
            spools: List of spool dictionaries
            
        Returns:
            Tuple of (valid_spools, warnings) where warnings contains messages about skipped entries
        """
        valid_spools = []
        warnings = []
        
        for idx, spool in enumerate(spools):
            if not isinstance(spool, dict):
                warnings.append(f"Entry {idx}: Not a dictionary, skipping")
                continue
            
            if 'spool_url' not in spool:
                warnings.append(f"Entry {idx}: Missing 'spool_url' field, skipping")
                continue
            
            if not spool['spool_url']:
                warnings.append(f"Entry {idx}: Empty 'spool_url' field, skipping")
                continue
            
            valid_spools.append(spool)
        
        return valid_spools, warnings


class QRCodeGenerator:
    """Generate QR code images from URLs."""

    def __init__(self, box_size: int = 10, border: int = 4, error_correction: str = 'M'):
        """Initialize QR code generator.
        
        Args:
            box_size: Size of each box in pixels (default: 10)
            border: Border size in boxes (default: 4)
            error_correction: Error correction level ('L', 'M', 'Q', 'H') (default: 'M')
        """
        self.box_size = box_size
        self.border = border
        
        # Map error correction string to qrcode constants
        error_correction_map = {
            'L': qrcode.constants.ERROR_CORRECT_L,
            'M': qrcode.constants.ERROR_CORRECT_M,
            'Q': qrcode.constants.ERROR_CORRECT_Q,
            'H': qrcode.constants.ERROR_CORRECT_H,
        }
        self.error_correction = error_correction_map.get(error_correction.upper(), 
                                                          qrcode.constants.ERROR_CORRECT_M)

    def generate(self, url: str) -> PilImage:
        """Generate a QR code image from a URL.
        
        Args:
            url: The URL to encode in the QR code
            
        Returns:
            PIL Image object containing the QR code
        """
        qr = qrcode.QRCode(
            version=1,
            error_correction=self.error_correction,
            box_size=self.box_size,
            border=self.border,
        )
        qr.add_data(url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        return img


class LabelGenerator:
    """Generate text labels for QR code images."""

    def __init__(self, font_size: int = 20, padding: int = 20):
        """Initialize label generator.
        
        Args:
            font_size: Font size for the label text (default: 20)
            padding: Padding between QR code and label in pixels (default: 20)
        """
        self.font_size = font_size
        self.padding = padding
        self.font = self._load_font()

    def _load_font(self) -> ImageFont.FreeTypeFont:
        """Load a font for text rendering.
        
        Returns:
            PIL ImageFont object
        """
        try:
            # Try to use a default system font
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", self.font_size)
        except (IOError, OSError):
            try:
                # Try alternative common font
                return ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", self.font_size)
            except (IOError, OSError):
                # Fall back to default font
                return ImageFont.load_default()

    def add_label(self, qr_image: PilImage, label_text: str) -> Image.Image:
        """Add a text label to the right of a QR code image.
        
        Args:
            qr_image: The QR code image
            label_text: Text to display in the label
            
        Returns:
            New PIL Image with QR code and label combined
        """
        # Convert QR image to RGB if needed
        if qr_image.mode != 'RGB':
            qr_image = qr_image.convert('RGB')
        
        # Calculate text dimensions
        draw = ImageDraw.Draw(qr_image)
        bbox = draw.textbbox((0, 0), label_text, font=self.font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Calculate new image dimensions
        qr_width, qr_height = qr_image.size
        new_width = qr_width + self.padding + text_width + self.padding
        new_height = max(qr_height, text_height + 2 * self.padding)
        
        # Create new image with white background
        new_image = Image.new('RGB', (new_width, new_height), 'white')
        
        # Paste QR code on the left
        qr_y_offset = (new_height - qr_height) // 2
        new_image.paste(qr_image, (0, qr_y_offset))
        
        # Draw text on the right
        draw = ImageDraw.Draw(new_image)
        text_x = qr_width + self.padding
        text_y = (new_height - text_height) // 2
        draw.text((text_x, text_y), label_text, fill='black', font=self.font)
        
        return new_image


class OutputManager:
    """Manage output directory and file operations."""

    def __init__(self, output_dir: Path):
        """Initialize output manager.
        
        Args:
            output_dir: Directory where QR code images will be saved
        """
        self.output_dir = output_dir

    def ensure_directory(self) -> None:
        """Create output directory if it doesn't exist.
        
        Raises:
            PermissionError: If directory cannot be created due to permissions
        """
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
        except PermissionError as e:
            raise PermissionError(f"Cannot create directory {self.output_dir}: {e}")

    def is_writable(self) -> bool:
        """Check if output directory is writable.
        
        Returns:
            True if directory is writable, False otherwise
        """
        return self.output_dir.exists() and self.output_dir.is_dir()

    @staticmethod
    def sanitize_filename(name: str) -> str:
        """Sanitize a string to create a valid filename.
        
        Args:
            name: The string to sanitize
            
        Returns:
            A sanitized filename safe for use on most filesystems
        """
        # Replace special characters with underscores
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', name)
        # Replace multiple underscores with single underscore
        sanitized = re.sub(r'_+', '_', sanitized)
        # Remove leading/trailing underscores and whitespace
        sanitized = sanitized.strip('_ ')
        # Limit length to 200 characters
        sanitized = sanitized[:200]
        
        return sanitized or "qrcode"

    def generate_filename(self, spool: Dict[str, Any], index: int) -> str:
        """Generate a unique filename for a spool's QR code.
        
        Args:
            spool: The spool dictionary
            index: Index of the spool in the list (for uniqueness)
            
        Returns:
            A sanitized filename (without extension)
        """
        # Try to use ID if available
        if 'id' in spool:
            spool_id = str(spool['id'])
            return self.sanitize_filename(f"spool_{spool_id}")
        
        # Otherwise use URL identifier if present
        url = spool.get('spool_url', '')
        if url:
            # Extract last part of URL (e.g., "mixEwc3T" from "https://spooldb.com/s/mixEwc3T")
            url_parts = url.rstrip('/').split('/')
            if len(url_parts) > 0:
                identifier = url_parts[-1]
                if identifier:  # Make sure identifier is not empty
                    return self.sanitize_filename(f"spool_{identifier}")
        
        # Fallback to index
        return f"spool_{index:04d}"

    def save_image(self, image: PilImage, filename: str) -> Path:
        """Save a QR code image to the output directory.
        
        Args:
            image: The PIL Image to save
            filename: The filename (without extension)
            
        Returns:
            Path to the saved file
        """
        output_path = self.output_dir / f"{filename}.png"
        image.save(output_path)
        return output_path


class SpoolLabelGenerator:
    """Main class coordinating QR code generation from spool data."""

    def __init__(self, input_file: Path, output_dir: Path, 
                 box_size: int = 10, error_correction: str = 'M', add_label: bool = False):
        """Initialize the spool label generator.
        
        Args:
            input_file: Path to JSON file containing spool data
            output_dir: Directory where QR codes will be saved
            box_size: Size of each QR code box in pixels
            error_correction: Error correction level ('L', 'M', 'Q', 'H')
            add_label: Whether to add color text labels to images
        """
        self.reader = SpoolDataReader(input_file)
        self.qr_generator = QRCodeGenerator(box_size=box_size, error_correction=error_correction)
        self.output_manager = OutputManager(output_dir)
        self.add_label = add_label
        self.label_generator = LabelGenerator() if add_label else None

    def generate_all(self) -> Tuple[int, List[str]]:
        """Generate QR codes for all spools in the input file.
        
        Returns:
            Tuple of (success_count, errors) where errors is a list of error messages
        """
        errors = []
        success_count = 0
        
        try:
            # Read and validate input file
            spools = self.reader.read()
            valid_spools, warnings = self.reader.validate_spools(spools)
            
            # Log warnings about skipped entries
            for warning in warnings:
                logger.warning(warning)
                errors.append(warning)
            
            # Ensure output directory exists
            try:
                self.output_manager.ensure_directory()
            except PermissionError as e:
                error_msg = str(e)
                logger.error(error_msg)
                errors.append(error_msg)
                return 0, errors
            
            # Generate QR codes for each valid spool
            for idx, spool in enumerate(valid_spools):
                try:
                    url = spool['spool_url']
                    qr_image = self.qr_generator.generate(url)
                    
                    # Add label if enabled
                    if self.add_label:
                        color = spool.get('color')
                        if color:
                            qr_image = self.label_generator.add_label(qr_image, color)
                        else:
                            warning = f"Entry {idx}: Missing or empty 'color' field, skipping label"
                            logger.warning(warning)
                            errors.append(warning)
                    
                    filename = self.output_manager.generate_filename(spool, idx)
                    output_path = self.output_manager.save_image(qr_image, filename)
                    
                    logger.info(f"Generated QR code: {output_path}")
                    success_count += 1
                    
                except Exception as e:
                    error_msg = f"Error processing spool {idx}: {e}"
                    logger.error(error_msg)
                    errors.append(error_msg)
                    continue
            
        except FileNotFoundError as e:
            error_msg = str(e)
            logger.error(error_msg)
            errors.append(error_msg)
        except json.JSONDecodeError as e:
            error_msg = f"Invalid JSON: {e}"
            logger.error(error_msg)
            errors.append(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            logger.error(error_msg)
            errors.append(error_msg)
        
        return success_count, errors
