"""Command-line interface for spool label generator."""

import logging
import sys
from pathlib import Path

import click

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


@click.command()
@click.argument(
    'input_file',
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    metavar='INPUT_FILE'
)
@click.argument(
    'output_dir',
    type=click.Path(path_type=Path),
    metavar='OUTPUT_DIR'
)
@click.option(
    '--box-size',
    type=int,
    default=10,
    show_default=True,
    help='Size of each QR code box in pixels'
)
@click.option(
    '--error-correction',
    type=click.Choice(['L', 'M', 'Q', 'H'], case_sensitive=False),
    default='M',
    show_default=True,
    help='QR code error correction level: L=7%, M=15%, Q=25%, H=30%'
)
@click.option(
    '--add-label/--no-label',
    default=False,
    show_default=True,
    help='Add color text label to the right of QR code'
)
@click.option(
    '-v', '--verbose',
    is_flag=True,
    help='Enable verbose output'
)
@click.version_option(version='0.1.0', prog_name='spool-labels')
def main(
    input_file: Path,
    output_dir: Path,
    box_size: int,
    error_correction: str,
    add_label: bool,
    verbose: bool
) -> int:
    """Generate QR code labels for filament spools from SpoolDB data.
    
    \b
    Examples:
      # Generate QR codes from JSON file
      spool-labels data/my-spools.json output/
    
      # Use custom QR code size
      spool-labels data/my-spools.json output/ --box-size 15
    
      # Use high error correction
      spool-labels data/my-spools.json output/ --error-correction H
    
      # Add color text labels
      spool-labels data/my-spools.json output/ --add-label
    
    For more information, visit: https://github.com/yourusername/spool-labels
    """
    setup_logging(verbose)
    
    logger = logging.getLogger(__name__)
    
    logger.info(f"Reading spool data from: {input_file}")
    logger.info(f"Output directory: {output_dir}")
    if add_label:
        logger.info("Label generation: enabled")
    
    # Create generator and process spools
    generator = SpoolLabelGenerator(
        input_file=input_file,
        output_dir=output_dir,
        box_size=box_size,
        error_correction=error_correction.upper(),
        add_label=add_label
    )
    
    success_count, errors = generator.generate_all()
    
    # Print summary
    click.echo("\n" + "=" * 50)
    click.echo(f"QR Code Generation Complete")
    click.echo("=" * 50)
    click.echo(f"Successfully generated: {success_count} QR code(s)")
    
    if errors:
        click.echo(f"Errors/Warnings: {len(errors)}")
        for error in errors:
            click.echo(f"  - {error}")
        click.echo("=" * 50)
        return 1 if success_count == 0 else 0
    
    click.echo("=" * 50)
    return 0


if __name__ == '__main__':
    sys.exit(main())
