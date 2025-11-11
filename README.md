# Spool Labels

Generate QR code labels for filament spools from SpoolDB data.

## Overview

`spool-labels` is a command-line tool that reads a JSON file containing filament spool information and generates QR code images for each spool's URL. This makes it easy to create printable labels that link directly to your spool data in SpoolDB.

## Installation

### From Source

1. Clone the repository:
```bash
git clone https://github.com/yourusername/spool-labels.git
cd spool-labels
```

2. Install the package in development mode:
```bash
pip install -e .
```

Or install with development dependencies:
```bash
pip install -e ".[dev]"
```

### Requirements

- Python 3.8 or higher
- Dependencies:
  - `qrcode[pil]` - QR code generation
  - `Pillow` - Image handling

## Usage

### Basic Usage

Generate QR codes from a JSON file:

```bash
spool-labels data/my-spools.json output/
```

This reads spool data from `data/my-spools.json` and saves QR code PNG images to the `output/` directory.

### Command-Line Options

```bash
spool-labels <input_file> <output_dir> [options]
```

**Positional Arguments:**
- `input_file` - Path to JSON file containing spool data
- `output_dir` - Directory where QR code images will be saved

**Optional Arguments:**
- `--box-size SIZE` - Size of each QR code box in pixels (default: 10)
- `--error-correction LEVEL` - Error correction level: L, M, Q, or H (default: M)
  - L = ~7% error correction
  - M = ~15% error correction
  - Q = ~25% error correction
  - H = ~30% error correction
- `--add-label` / `--no-label` - Add color text label to the right of QR code (default: no-label)
- `-v, --verbose` - Enable verbose output
- `--version` - Show version and exit
- `-h, --help` - Show help message

### Examples

**Generate with custom QR code size:**
```bash
spool-labels data/my-spools.json output/ --box-size 15
```

**Use high error correction for better scanning reliability:**
```bash
spool-labels data/my-spools.json output/ --error-correction H
```

**Add color text labels for easy identification:**
```bash
spool-labels data/my-spools.json output/ --add-label
```

**Enable verbose logging:**
```bash
spool-labels data/my-spools.json output/ --verbose
```

## Input File Format

The input JSON file should contain an array of spool objects. Each object must have a `spool_url` field. Example:

```json
[
  {
    "id": "c98dac52-09b5-44ec-8f38-49c43d569895",
    "spool_url": "https://spooldb.com/s/mixEwc3T",
    "brand": "Bambu Lab",
    "material": "PETG",
    "color": "Clear (32101)"
  },
  {
    "id": "b3bbfd94-4fc2-494f-b313-0adea446f424",
    "spool_url": "https://spooldb.com/s/RHeAYSNH",
    "brand": "Bambu Lab",
    "material": "PLA",
    "color": "Black"
  }
]
```

**Required Fields:**
- `spool_url` - URL to encode in the QR code

**Optional Fields:**
- `id` - Used for filename generation (if not present, URL identifier is used)
- All other fields are ignored but can be present

## Output

The tool generates PNG images named using the spool ID or URL identifier:
- `spool_<id>.png` (if ID is present)
- `spool_<url_identifier>.png` (extracted from URL)
- `spool_0001.png` (fallback using index)

QR codes are generated with:
- Minimum 200×200 pixel resolution
- PNG format
- Black QR code on white background
- Configurable error correction

## Error Handling

The tool handles common errors gracefully:
- **Missing input file**: Reports file not found error
- **Invalid JSON**: Reports JSON parsing error with details
- **Missing `spool_url` field**: Skips entry with warning
- **Permission errors**: Reports if output directory cannot be created/written
- **Individual spool errors**: Continues processing remaining spools

A summary is displayed at the end showing:
- Number of successfully generated QR codes
- Any errors or warnings encountered

## Development

### Running Tests

Install development dependencies:
```bash
pip install -e ".[dev]"
```

Run the test suite:
```bash
pytest
```

Run with coverage report:
```bash
pytest --cov=spool_labels --cov-report=term-missing
```

### Project Structure

```
spool-labels/
├── spool_labels/          # Main package
│   ├── __init__.py
│   ├── cli.py            # Command-line interface
│   └── generator.py      # Core QR generation logic
├── tests/                # Test suite
│   ├── conftest.py       # Test fixtures
│   ├── test_reader.py
│   ├── test_qr_generator.py
│   ├── test_output_manager.py
│   └── test_integration.py
├── data/                 # Example data
├── pyproject.toml        # Project metadata
└── README.md
```

## License

MIT

## Contributing

Contributions are welcome! Please open an issue or pull request.
