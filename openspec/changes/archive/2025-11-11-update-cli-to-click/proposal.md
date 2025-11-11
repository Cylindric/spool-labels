# Change: Update CLI to use Click instead of argparse

## Why
The current CLI uses Python's built-in `argparse` module. Migrating to `click` will provide a better user experience with improved help formatting, better error messages, automatic type validation, and more flexible argument handling. Click is a widely-adopted CLI framework that reduces boilerplate and provides features like command chaining, progress bars, and colored output that may be useful for future enhancements.

## What Changes
- Replace `argparse` with `click` for CLI argument parsing
- Maintain identical functionality and command-line interface
- Preserve all existing arguments (input_file, output_dir, --box-size, --error-correction, --verbose, --version)
- Add `click` as a project dependency
- Update any affected tests to work with the new CLI implementation

## Impact
- Affected specs: `qr-code-generator` (CLI Interface requirement modified)
- Affected code: `spool_labels/cli.py`, `pyproject.toml`
- External dependencies: Add `click` library
- User impact: None - command-line interface remains backward compatible
