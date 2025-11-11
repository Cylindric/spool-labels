"""Integration tests for SpoolLabelGenerator."""

import pytest
from pathlib import Path

from spool_labels.generator import SpoolLabelGenerator


class TestSpoolLabelGenerator:
    """Integration test cases for SpoolLabelGenerator."""

    def test_generate_all_success(self, sample_json_file, tmp_path):
        """Test generating QR codes for all spools successfully."""
        output_dir = tmp_path / "qr_output"
        
        generator = SpoolLabelGenerator(
            input_file=sample_json_file,
            output_dir=output_dir
        )
        
        success_count, errors = generator.generate_all()
        
        assert success_count == 2
        assert len(errors) == 0
        assert output_dir.exists()
        
        # Check that files were created
        output_files = list(output_dir.glob("*.png"))
        assert len(output_files) == 2

    def test_generate_all_creates_output_dir(self, sample_json_file, tmp_path):
        """Test that output directory is created if it doesn't exist."""
        output_dir = tmp_path / "new_dir" / "qr_output"
        
        assert not output_dir.exists()
        
        generator = SpoolLabelGenerator(
            input_file=sample_json_file,
            output_dir=output_dir
        )
        
        success_count, errors = generator.generate_all()
        
        assert output_dir.exists()
        assert success_count == 2

    def test_generate_all_with_invalid_entries(self, tmp_path):
        """Test generating QR codes with some invalid entries."""
        import json
        
        # Create JSON with mixed valid/invalid entries
        json_file = tmp_path / "mixed.json"
        data = [
            {"id": "1", "spool_url": "https://example.com/1"},
            {"id": "2"},  # Missing spool_url
            {"id": "3", "spool_url": "https://example.com/3"},
        ]
        with open(json_file, 'w') as f:
            json.dump(data, f)
        
        output_dir = tmp_path / "output"
        generator = SpoolLabelGenerator(json_file, output_dir)
        
        success_count, errors = generator.generate_all()
        
        assert success_count == 2
        assert len(errors) == 1  # One warning about skipped entry
        
        output_files = list(output_dir.glob("*.png"))
        assert len(output_files) == 2

    def test_generate_all_nonexistent_file(self, tmp_path):
        """Test generating from non-existent file."""
        nonexistent = tmp_path / "does_not_exist.json"
        output_dir = tmp_path / "output"
        
        generator = SpoolLabelGenerator(nonexistent, output_dir)
        success_count, errors = generator.generate_all()
        
        assert success_count == 0
        assert len(errors) > 0
        assert "not found" in errors[0].lower()

    def test_generate_all_invalid_json(self, invalid_json_file, tmp_path):
        """Test generating from invalid JSON file."""
        output_dir = tmp_path / "output"
        
        generator = SpoolLabelGenerator(invalid_json_file, output_dir)
        success_count, errors = generator.generate_all()
        
        assert success_count == 0
        assert len(errors) > 0
        assert "json" in errors[0].lower()

    def test_generate_all_with_custom_settings(self, sample_json_file, tmp_path):
        """Test generating with custom box size and error correction."""
        output_dir = tmp_path / "output"
        
        generator = SpoolLabelGenerator(
            input_file=sample_json_file,
            output_dir=output_dir,
            box_size=15,
            error_correction='H'
        )
        
        success_count, errors = generator.generate_all()
        
        assert success_count == 2
        assert len(errors) == 0

    def test_generate_all_with_labels(self, sample_json_file, tmp_path):
        """Test generating QR codes with color labels."""
        output_dir = tmp_path / "qr_output_labeled"
        
        generator = SpoolLabelGenerator(
            input_file=sample_json_file,
            output_dir=output_dir,
            add_label=True
        )
        
        success_count, errors = generator.generate_all()
        
        assert success_count == 2
        # No errors expected since sample data has color fields
        assert len(errors) == 0
        
        # Check that files were created
        output_files = list(output_dir.glob("*.png"))
        assert len(output_files) == 2
        
        # Verify images are wider (have labels)
        from PIL import Image
        for file in output_files:
            img = Image.open(file)
            # Labeled images should be wider than 200x200 default QR
            assert img.width > 200

    def test_generate_all_with_labels_missing_color(self, tmp_path):
        """Test generating QR codes with labels when color field is missing."""
        import json
        
        # Create test data without color field
        test_data = [
            {
                "id": "test-1",
                "spool_url": "https://example.com/1"
            }
        ]
        
        json_file = tmp_path / "no_color.json"
        with open(json_file, 'w') as f:
            json.dump(test_data, f)
        
        output_dir = tmp_path / "qr_output"
        
        generator = SpoolLabelGenerator(
            input_file=json_file,
            output_dir=output_dir,
            add_label=True
        )
        
        success_count, errors = generator.generate_all()
        
        # Should still succeed but with a warning
        assert success_count == 1
        assert len(errors) == 1
        assert "Missing or empty 'color' field" in errors[0]

    def test_generate_all_with_labels_disabled(self, sample_json_file, tmp_path):
        """Test that labels are not added when disabled."""
        output_dir = tmp_path / "qr_output_no_label"
        
        generator = SpoolLabelGenerator(
            input_file=sample_json_file,
            output_dir=output_dir,
            add_label=False
        )
        
        success_count, errors = generator.generate_all()
        
        assert success_count == 2
        
        # Verify images are standard QR size (not wider)
        from PIL import Image
        output_files = list(output_dir.glob("*.png"))
        for file in output_files:
            img = Image.open(file)
            # Standard QR images should be square or close to square
            assert abs(img.width - img.height) < 50
