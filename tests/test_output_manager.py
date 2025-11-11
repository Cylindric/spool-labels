"""Tests for OutputManager."""

import pytest
from pathlib import Path
from PIL import Image

from spool_labels.generator import OutputManager


class TestOutputManager:
    """Test cases for OutputManager class."""

    def test_ensure_directory_creates_dir(self, tmp_path):
        """Test that ensure_directory creates the directory."""
        output_dir = tmp_path / "new_output"
        manager = OutputManager(output_dir)
        
        assert not output_dir.exists()
        manager.ensure_directory()
        assert output_dir.exists()
        assert output_dir.is_dir()

    def test_ensure_directory_nested(self, tmp_path):
        """Test creating nested directories."""
        output_dir = tmp_path / "level1" / "level2" / "level3"
        manager = OutputManager(output_dir)
        
        manager.ensure_directory()
        assert output_dir.exists()

    def test_ensure_directory_already_exists(self, output_dir):
        """Test that ensure_directory works when directory already exists."""
        manager = OutputManager(output_dir)
        manager.ensure_directory()  # Should not raise error
        assert output_dir.exists()

    def test_is_writable(self, output_dir):
        """Test checking if directory is writable."""
        manager = OutputManager(output_dir)
        assert manager.is_writable()

    def test_is_writable_nonexistent(self, tmp_path):
        """Test is_writable returns False for non-existent directory."""
        nonexistent = tmp_path / "does_not_exist"
        manager = OutputManager(nonexistent)
        assert not manager.is_writable()

    def test_sanitize_filename_basic(self):
        """Test basic filename sanitization."""
        result = OutputManager.sanitize_filename("normal_filename")
        assert result == "normal_filename"

    def test_sanitize_filename_special_chars(self):
        """Test sanitizing special characters."""
        result = OutputManager.sanitize_filename("file<>:name/with\\bad|chars?*")
        assert "<" not in result
        assert ">" not in result
        assert ":" not in result
        assert "/" not in result
        assert "\\" not in result
        assert "|" not in result
        assert "?" not in result
        assert "*" not in result

    def test_sanitize_filename_multiple_underscores(self):
        """Test collapsing multiple underscores."""
        result = OutputManager.sanitize_filename("file___name")
        assert result == "file_name"

    def test_sanitize_filename_strip_underscores(self):
        """Test stripping leading/trailing underscores."""
        result = OutputManager.sanitize_filename("__filename__")
        assert result == "filename"

    def test_sanitize_filename_empty(self):
        """Test sanitizing empty string returns default."""
        result = OutputManager.sanitize_filename("")
        assert result == "qrcode"

    def test_sanitize_filename_only_special_chars(self):
        """Test sanitizing only special characters returns default."""
        result = OutputManager.sanitize_filename("<>:|?*")
        assert result == "qrcode"

    def test_generate_filename_with_id(self):
        """Test filename generation with spool ID."""
        manager = OutputManager(Path("/tmp"))
        spool = {"id": "abc-123-xyz", "spool_url": "https://example.com"}
        
        filename = manager.generate_filename(spool, 0)
        assert filename == "spool_abc-123-xyz"

    def test_generate_filename_from_url(self):
        """Test filename generation from URL."""
        manager = OutputManager(Path("/tmp"))
        spool = {"spool_url": "https://spooldb.com/s/ABC123"}
        
        filename = manager.generate_filename(spool, 0)
        assert filename == "spool_ABC123"

    def test_generate_filename_fallback_to_index(self):
        """Test filename generation falls back to index."""
        manager = OutputManager(Path("/tmp"))
        spool = {}  # No URL at all
        
        filename = manager.generate_filename(spool, 42)
        assert filename == "spool_0042"

    def test_save_image(self, output_dir):
        """Test saving an image."""
        manager = OutputManager(output_dir)
        
        # Create a simple test image
        img = Image.new('RGB', (100, 100), color='white')
        
        output_path = manager.save_image(img, "test_qr")
        
        assert output_path.exists()
        assert output_path.name == "test_qr.png"
        assert output_path.parent == output_dir
