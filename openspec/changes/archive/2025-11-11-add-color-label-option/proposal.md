# Change: Add Optional Color Label to QR Code Images

## Why
Users want to easily identify spools by their color when printing labels. Currently, QR codes contain only the URL with no visual identification. Adding an optional text label showing the spool color to the right of the QR code will make physical labels more useful and easier to identify at a glance.

## What Changes
- Add optional capability to include color text label on generated images
- Add CLI option `--add-label` to enable text label generation
- Position text label to the right of the QR code in the output image
- Use the `color` field from spool JSON data for label content
- Maintain backward compatibility - labels disabled by default
- Handle missing `color` field gracefully (skip label or use placeholder)

## Impact
- Affected specs: `qr-code-generator` (new requirement for text label generation)
- Affected code: `spool_labels/generator.py` (QR code generation and image composition), `spool_labels/cli.py` (new CLI option)
- External dependencies: None (Pillow already available for text rendering)
- User impact: Optional feature - existing usage patterns unchanged
