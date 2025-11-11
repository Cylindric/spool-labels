"""Tests for LabelGenerator."""

import pytest
from PIL import Image

from spool_labels.generator import LabelGenerator


class TestLabelGenerator:
    """Test cases for LabelGenerator class."""

    def test_init_default_params(self):
        """Test initialization with default parameters."""
        generator = LabelGenerator()
        assert generator.font_size == 20
        assert generator.padding == 20
        assert generator.font is not None

    def test_init_custom_params(self):
        """Test initialization with custom parameters."""
        generator = LabelGenerator(font_size=30, padding=40)
        assert generator.font_size == 30
        assert generator.padding == 40

    def test_add_label_basic(self):
        """Test adding a basic label to a QR code."""
        generator = LabelGenerator()
        
        # Create a simple QR code image
        qr_image = Image.new('RGB', (200, 200), 'white')
        
        # Add label
        result = generator.add_label(qr_image, "Test Color")
        
        # Verify result is an image
        assert isinstance(result, Image.Image)
        # Verify image is wider (has label added)
        assert result.width > qr_image.width
        # Verify height is at least as tall as original
        assert result.height >= qr_image.height

    def test_add_label_long_text(self):
        """Test adding a long label text."""
        generator = LabelGenerator()
        qr_image = Image.new('RGB', (200, 200), 'white')
        
        long_text = "Very Long Color Name (12345)"
        result = generator.add_label(qr_image, long_text)
        
        # Should handle long text without error
        assert result.width > qr_image.width

    def test_add_label_special_characters(self):
        """Test adding label with special characters."""
        generator = LabelGenerator()
        qr_image = Image.new('RGB', (200, 200), 'white')
        
        special_text = "Color™ (№123)"
        result = generator.add_label(qr_image, special_text)
        
        # Should handle special characters
        assert result.width > qr_image.width

    def test_add_label_preserves_qr_code(self):
        """Test that adding label preserves the QR code."""
        generator = LabelGenerator()
        
        # Create QR with distinct pattern
        qr_image = Image.new('RGB', (200, 200), 'white')
        # Draw a black square in top-left to verify it's preserved
        for x in range(50):
            for y in range(50):
                qr_image.putpixel((x, y), (0, 0, 0))
        
        result = generator.add_label(qr_image, "Test")
        
        # Check that the black square is still present in the QR code area
        # The QR code should be on the left side of the composite image
        # Check middle of the black square in its original position
        y_offset = (result.height - 200) // 2  # Calculate vertical offset
        assert result.getpixel((25, y_offset + 25)) == (0, 0, 0)  # Middle of black square

    def test_add_label_converts_mode(self):
        """Test that non-RGB images are converted."""
        generator = LabelGenerator()
        
        # Create image in L mode (grayscale)
        qr_image = Image.new('L', (200, 200), 255)
        
        result = generator.add_label(qr_image, "Test")
        
        # Result should be RGB
        assert result.mode == 'RGB'

    def test_add_label_empty_string(self):
        """Test adding an empty label."""
        generator = LabelGenerator()
        qr_image = Image.new('RGB', (200, 200), 'white')
        
        result = generator.add_label(qr_image, "")
        
        # Should still create composite image (just wider)
        assert result.width > qr_image.width

    def test_add_label_background_is_white(self):
        """Test that the label background is white."""
        generator = LabelGenerator()
        qr_image = Image.new('RGB', (200, 200), 'white')
        
        result = generator.add_label(qr_image, "Test")
        
        # Check pixel in label area (far right) is white
        label_x = result.width - 10
        label_y = result.height // 2
        pixel = result.getpixel((label_x, label_y))
        # Should be white or close to white (might be text)
        assert pixel[0] > 200 or pixel == (0, 0, 0)  # white background or black text
