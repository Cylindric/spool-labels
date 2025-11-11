"""Command-line interface for spool label generator."""

import argparse
import logging
import sys
from pathlib import Path

from spool_labels.generator import SpoolLabelGenerator


def setup_logging(verbose: bool = False) -> None:
    """Configure logging for the application.
    
    Args:
        verbose: If True, set logging level to DEBUG, otherwise INFO
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(levelname)s: %(message)s'
    )


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.
    
    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        prog='spool-labels',
        description='Generate QR code labels for filament spools from SpoolDB data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate QR codes from JSON file
  spool-labels data/my-spools.json output/

  # Use custom QR code size
  spool-labels data/my-spools.json output/ --box-size 15

  # Use high error correction
  spool-labels data/my-spools.json output/ --error-correction H

For more information, visit: https://github.com/yourusername/spool-labels
        """
    )
    
    parser.add_argument(
        'input_file',
        type=Path,
        help='Path to JSON file containing spool data'
    )
    
    parser.add_argument(
        'output_dir',
        type=Path,
        help='Directory where QR code images will be saved'
    )
    
    parser.add_argument(
        '--box-size',
        type=int,
        default=10,
        help='Size of each QR code box in pixels (default: 10)'
    )
    
    parser.add_argument(
        '--error-correction',
        choices=['L', 'M', 'Q', 'H'],
        default='M',
        help='QR code error correction level: L=7%%, M=15%%, Q=25%%, H=30%% (default: M)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 0.1.0'
    )
    
    return parser.parse_args()


def main() -> int:
    """Main entry point for the CLI.
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    args = parse_args()
    setup_logging(args.verbose)
    
    logger = logging.getLogger(__name__)
    
    # Validate input file exists
    if not args.input_file.exists():
        logger.error(f"Input file not found: {args.input_file}")
        return 1
    
    logger.info(f"Reading spool data from: {args.input_file}")
    logger.info(f"Output directory: {args.output_dir}")
    
    # Create generator and process spools
    generator = SpoolLabelGenerator(
        input_file=args.input_file,
        output_dir=args.output_dir,
        box_size=args.box_size,
        error_correction=args.error_correction
    )
    
    success_count, errors = generator.generate_all()
    
    # Print summary
    print("\n" + "=" * 50)
    print(f"QR Code Generation Complete")
    print("=" * 50)
    print(f"Successfully generated: {success_count} QR code(s)")
    
    if errors:
        print(f"Errors/Warnings: {len(errors)}")
        for error in errors:
            print(f"  - {error}")
        print("=" * 50)
        return 1 if success_count == 0 else 0
    
    print("=" * 50)
    return 0


if __name__ == '__main__':
    sys.exit(main())
