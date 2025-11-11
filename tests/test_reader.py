"""Tests for SpoolDataReader."""

import json
import pytest
from pathlib import Path

from spool_labels.generator import SpoolDataReader


class TestSpoolDataReader:
    """Test cases for SpoolDataReader class."""

    def test_read_valid_json_file(self, sample_json_file):
        """Test reading a valid JSON file."""
        reader = SpoolDataReader(sample_json_file)
        data = reader.read()
        
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]['id'] == 'test-id-1'
        assert data[0]['spool_url'] == 'https://spooldb.com/s/ABC123'

    def test_read_nonexistent_file(self, tmp_path):
        """Test reading a non-existent file raises FileNotFoundError."""
        nonexistent = tmp_path / "does_not_exist.json"
        reader = SpoolDataReader(nonexistent)
        
        with pytest.raises(FileNotFoundError):
            reader.read()

    def test_read_invalid_json(self, invalid_json_file):
        """Test reading invalid JSON raises JSONDecodeError."""
        reader = SpoolDataReader(invalid_json_file)
        
        with pytest.raises(json.JSONDecodeError):
            reader.read()

    def test_validate_spools_all_valid(self, sample_spool_data):
        """Test validation with all valid spools."""
        reader = SpoolDataReader(Path("dummy.json"))
        valid, warnings = reader.validate_spools(sample_spool_data)
        
        assert len(valid) == 2
        assert len(warnings) == 0

    def test_validate_spools_missing_url(self):
        """Test validation skips spools without spool_url."""
        reader = SpoolDataReader(Path("dummy.json"))
        data = [
            {"id": "1", "spool_url": "https://example.com"},
            {"id": "2"},  # Missing spool_url
            {"id": "3", "spool_url": "https://example.com/3"}
        ]
        
        valid, warnings = reader.validate_spools(data)
        
        assert len(valid) == 2
        assert len(warnings) == 1
        assert "Missing 'spool_url'" in warnings[0]

    def test_validate_spools_empty_url(self):
        """Test validation skips spools with empty spool_url."""
        reader = SpoolDataReader(Path("dummy.json"))
        data = [
            {"id": "1", "spool_url": "https://example.com"},
            {"id": "2", "spool_url": ""},  # Empty spool_url
        ]
        
        valid, warnings = reader.validate_spools(data)
        
        assert len(valid) == 1
        assert len(warnings) == 1
        assert "Empty 'spool_url'" in warnings[0]

    def test_validate_spools_not_dict(self):
        """Test validation skips non-dictionary entries."""
        reader = SpoolDataReader(Path("dummy.json"))
        data = [
            {"id": "1", "spool_url": "https://example.com"},
            "not a dict",
            {"id": "2", "spool_url": "https://example.com/2"}
        ]
        
        valid, warnings = reader.validate_spools(data)
        
        assert len(valid) == 2
        assert len(warnings) == 1
        assert "Not a dictionary" in warnings[0]
