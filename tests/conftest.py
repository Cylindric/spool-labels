"""Test configuration and fixtures."""

import json
import pytest
from pathlib import Path


@pytest.fixture
def sample_spool_data():
    """Sample spool data for testing."""
    return [
        {
            "id": "test-id-1",
            "spool_url": "https://spooldb.com/s/ABC123",
            "brand": "Test Brand",
            "material": "PLA",
            "color": "Red"
        },
        {
            "id": "test-id-2",
            "spool_url": "https://spooldb.com/s/XYZ789",
            "brand": "Another Brand",
            "material": "PETG",
            "color": "Blue"
        }
    ]


@pytest.fixture
def sample_json_file(tmp_path, sample_spool_data):
    """Create a temporary JSON file with sample spool data."""
    json_file = tmp_path / "test_spools.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(sample_spool_data, f)
    return json_file


@pytest.fixture
def invalid_json_file(tmp_path):
    """Create a temporary file with invalid JSON."""
    json_file = tmp_path / "invalid.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        f.write("{invalid json content")
    return json_file


@pytest.fixture
def output_dir(tmp_path):
    """Create a temporary output directory."""
    output = tmp_path / "output"
    output.mkdir()
    return output
