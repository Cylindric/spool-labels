"""Tests for QRCodeGenerator."""

import pytest
from PIL import Image

from spool_labels.generator import QRCodeGenerator


class TestQRCodeGenerator:
    """Test cases for QRCodeGenerator class."""

    def test_generate_qr_code(self):
        """Test basic QR code generation."""
        generator = QRCodeGenerator()
        url = "https://spooldb.com/s/ABC123"
        
        img = generator.generate(url)
        
        assert img is not None
        # QRCode library returns PilImage object which has an underlying PIL Image
        # Default box_size=10, border=4, so minimum size should be reasonable
        assert img.size[0] >= 200  # At least 200x200 pixels as per spec
        assert img.size[1] >= 200

    def test_generate_with_custom_box_size(self):
        """Test QR code generation with custom box size."""
        generator = QRCodeGenerator(box_size=20)
        url = "https://spooldb.com/s/ABC123"
        
        img = generator.generate(url)
        
        assert img is not None
        # Larger box size should create larger image
        assert img.size[0] > 200

    def test_error_correction_levels(self):
        """Test all error correction levels."""
        url = "https://spooldb.com/s/ABC123"
        
        for level in ['L', 'M', 'Q', 'H']:
            generator = QRCodeGenerator(error_correction=level)
            img = generator.generate(url)
            assert img is not None

    def test_generate_empty_string(self):
        """Test QR code generation with empty string."""
        generator = QRCodeGenerator()
        
        # Should not raise an error, QR codes can encode empty data
        img = generator.generate("")
        assert img is not None

    def test_generate_long_url(self):
        """Test QR code generation with long URL."""
        generator = QRCodeGenerator()
        long_url = "https://spooldb.com/s/" + "A" * 500
        
        img = generator.generate(long_url)
        assert img is not None
