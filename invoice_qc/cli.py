"""
Command-Line Interface for Invoice QC System
Provides extract, validate, and full-run commands.
"""

import argparse
import json
import sys
from pathlib import Path
import logging

from .extractor import InvoiceExtractor
from .validator import InvoiceValidator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def extract_command(args):
    """Extract invoices from PDFs."""
    logger.info(f"Extracting invoices from: {args.pdf_dir}")
    
    extractor = InvoiceExtractor()
    invoices = extractor.extract_from_folder(Path(args.pdf_dir))
    
    # Save to file
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(invoices, f, indent=2)
    
    logger.info(f"Extracted {len(invoices)} invoices to {output_path}")
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"EXTRACTION COMPLETE")
    print(f"{'='*50}")
    print(f"Total invoices extracted: {len(invoices)}")
    print(f"Output file: {output_path}")
    
    extraction_errors = sum(1 for inv in invoices if inv.get('extraction_error'))
    if extraction_errors > 0:
        print(f"⚠️  {extraction_errors} invoices had extraction errors")
    
    return 0


def validate_command(args):
    """Validate extracted invoices."""
    logger.info(f"Validating invoices from: {args.input}")
    
    # Load invoices
    input_path = Path(args.input)
    if not input_path.exists():
        logger.error(f"Input file not found: {input_path}")
        return 1
    
    with open(input_path, 'r') as f:
        invoices = json.load(f)
    
    # Validate
    validator = InvoiceValidator()
    results = validator.validate_batch(invoices)
    
    # Save report
    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"Validation report saved to {report_path}")
    
    # Print summary
    summary = results['summary']
    print(f"\n{'='*50}")
    print(f"VALIDATION SUMMARY")
    print(f"{'='*50}")
    print(f"Total invoices: {summary['total_invoices']}")
    print(f"✅ Valid: {summary['valid_invoices']}")
    print(f"❌ Invalid: {summary['invalid_invoices']}")
    
    if summary['error_counts']:
        print(f"\nTop Error Types:")
        sorted_errors = sorted(
            summary['error_counts'].items(),
            key=lambda x: x[1],
            reverse=True
        )
        for error_type, count in sorted_errors[:5]:
            print(f"  • {error_type}: {count}")
    
    print(f"\nDetailed report: {report_path}")
    
    # Exit with error code if any invalid
    return 1 if summary['invalid_invoices'] > 0 else 0


def full_run_command(args):
    """Extract and validate in one command."""
    logger.info("Running full extraction and validation pipeline")
    
    # Extract
    print("\n[1/2] EXTRACTION PHASE")
    print("="*50)
    extractor = InvoiceExtractor()
    invoices = extractor.extract_from_folder(Path(args.pdf_dir))
    print(f"✓ Extracted {len(invoices)} invoices")
    
    # Validate
    print("\n[2/2] VALIDATION PHASE")
    print("="*50)
    validator = InvoiceValidator()
    results = validator.validate_batch(invoices)
    
    # Save report
    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    # Print summary
    summary = results['summary']
    print(f"\n{'='*50}")
    print(f"FINAL RESULTS")
    print(f"{'='*50}")
    print(f"Total invoices processed: {summary['total_invoices']}")
    print(f"✅ Valid: {summary['valid_invoices']} "
          f"({summary['valid_invoices']/summary['total_invoices']*100:.1f}%)")
    print(f"❌ Invalid: {summary['invalid_invoices']} "
          f"({summary['invalid_invoices']/summary['total_invoices']*100:.1f}%)")
    
    if summary['error_counts']:
        print(f"\nError Breakdown:")
        sorted_errors = sorted(
            summary['error_counts'].items(),
            key=lambda x: x[1],
            reverse=True
        )
        for error_type, count in sorted_errors:
            percentage = count / summary['total_invoices'] * 100
            print(f"  • {error_type}: {count} ({percentage:.1f}%)")
    
    print(f"\n📄 Full report: {report_path}")
    print("="*50)
    
    # Exit with error code if any invalid
    return 1 if summary['invalid_invoices'] > 0 else 0


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Invoice Quality Control System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract only
  python -m invoice_qc.cli extract --pdf-dir pdfs --output extracted.json
  
  # Validate only
  python -m invoice_qc.cli validate --input extracted.json --report report.json
  
  # Full pipeline
  python -m invoice_qc.cli full-run --pdf-dir pdfs --report report.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Extract command
    extract_parser = subparsers.add_parser('extract', help='Extract data from PDFs')
    extract_parser.add_argument(
        '--pdf-dir',
        required=True,
        help='Directory containing PDF invoices'
    )
    extract_parser.add_argument(
        '--output',
        default='extracted_invoices.json',
        help='Output JSON file (default: extracted_invoices.json)'
    )
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate extracted invoices')
    validate_parser.add_argument(
        '--input',
        required=True,
        help='Input JSON file with extracted invoices'
    )
    validate_parser.add_argument(
        '--report',
        default='validation_report.json',
        help='Output validation report file (default: validation_report.json)'
    )
    
    # Full-run command
    fullrun_parser = subparsers.add_parser('full-run', help='Extract and validate')
    fullrun_parser.add_argument(
        '--pdf-dir',
        required=True,
        help='Directory containing PDF invoices'
    )
    fullrun_parser.add_argument(
        '--report',
        default='validation_report.json',
        help='Output validation report file (default: validation_report.json)'
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    try:
        if args.command == 'extract':
            return extract_command(args)
        elif args.command == 'validate':
            return validate_command(args)
        elif args.command == 'full-run':
            return full_run_command(args)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())