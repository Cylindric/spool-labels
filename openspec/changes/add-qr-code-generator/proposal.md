# Change: Add QR Code Generator for Spool Labels

## Why
Users need a way to generate QR code labels for their filament spools from SpoolDB data. Currently there is no mechanism to read spool data from a JSON file and create printable QR code images that link to the spool URLs.

## What Changes
- Add capability to read JSON files containing spool data with `spool_url` fields
- Generate PNG images containing QR codes for each spool URL
- Save generated QR code images to a specified output directory
- Implement as a Python CLI tool for command-line execution
- Support batch processing of multiple spools from a single JSON file

## Impact
- Affected specs: `qr-code-generator` (new capability)
- Affected code: New Python module and CLI entry point
- External dependencies: Will require QR code generation library (e.g., `qrcode`, `Pillow`)
