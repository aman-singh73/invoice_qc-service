"""
Invoice Validation Module
Implements comprehensive validation rules for invoice quality control.
"""

from typing import List, Dict, Any, Set
from datetime import datetime
from collections import defaultdict
import logging

from .models import Invoice, ValidationResult, ValidationSummary

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InvoiceValidator:
    """Validates invoices against business rules and data quality checks."""
    
    # Configuration
    ALLOWED_CURRENCIES = {'EUR', 'USD', 'GBP', 'INR'}
    TOLERANCE = 0.02  # Tolerance for financial calculations
    MAX_AMOUNT = 1_000_000  # Maximum reasonable invoice amount
    
    def __init__(self):
        self.seen_invoices: Set[str] = set()
    
    def validate_batch(self, invoices: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate a batch of invoices and return comprehensive results.
        
        Args:
            invoices: List of invoice dictionaries
            
        Returns:
            Dictionary containing individual results and summary
        """
        results = []
        error_counts = defaultdict(int)
        
        self.seen_invoices.clear()
        
        for invoice_data in invoices:
            invoice = Invoice.from_dict(invoice_data)
            result = self.validate_single(invoice)
            
            # Create result by merging original invoice data with validation
            result_dict = {
                **invoice_data,  # Include ALL original invoice fields
                **result.to_dict()  # Add validation fields (is_valid, errors, warnings)
            }
            
            results.append(result_dict)
            
            # Count errors
            for error in result.errors:
                error_type = error.split(':')[0] if ':' in error else error
                error_counts[error_type] += 1
        
        # Create summary
        valid_count = sum(1 for r in results if r['is_valid'])
        summary = ValidationSummary(
            total_invoices=len(invoices),
            valid_invoices=valid_count,
            invalid_invoices=len(invoices) - valid_count,
            error_counts=dict(error_counts)
        )
        
        return {
            'summary': summary.to_dict(),
            'results': results
        }
    
    def validate_single(self, invoice: Invoice) -> ValidationResult:
        """
        Validate a single invoice against all rules.
        
        Args:
            invoice: Invoice object to validate
            
        Returns:
            ValidationResult object
        """
        invoice_id = invoice.invoice_number or invoice.source_file or 'unknown'
        errors = []
        warnings = []
        
        # Skip if extraction failed
        if invoice.extraction_error:
            errors.append(f"extraction_failed: {invoice.extraction_error}")
            return ValidationResult(invoice_id=invoice_id, is_valid=False, errors=errors)
        
        # === COMPLETENESS RULES ===
        errors.extend(self._check_required_fields(invoice))
        
        # === FORMAT/TYPE RULES ===
        errors.extend(self._check_date_formats(invoice))
        errors.extend(self._check_currency_format(invoice))
        errors.extend(self._check_numeric_values(invoice))
        
        # === BUSINESS LOGIC RULES ===
        errors.extend(self._check_totals_calculation(invoice))
        errors.extend(self._check_line_items_sum(invoice))
        errors.extend(self._check_date_ordering(invoice))
        errors.extend(self._check_positive_amounts(invoice))
        
        # === ANOMALY DETECTION RULES ===
        errors.extend(self._check_duplicate_invoice(invoice))
        warnings.extend(self._check_reasonable_amounts(invoice))
        
        is_valid = len(errors) == 0
        
        return ValidationResult(
            invoice_id=invoice_id,
            is_valid=is_valid,
            errors=errors,
            warnings=warnings
        )
    
    # ========== COMPLETENESS RULES ==========
    
    def _check_required_fields(self, invoice: Invoice) -> List[str]:
        """Check that all required fields are present and non-empty."""
        errors = []
        required_fields = [
            ('invoice_number', 'Invoice number'),
            ('invoice_date', 'Invoice date'),
            ('seller_name', 'Seller name'),
            ('buyer_name', 'Buyer name'),
            ('currency', 'Currency'),
            ('net_total', 'Net total'),
            ('tax_amount', 'Tax amount'),
            ('gross_total', 'Gross total'),
        ]
        
        for field_name, display_name in required_fields:
            value = getattr(invoice, field_name)
            if value is None or value == '':
                errors.append(f"missing_field: {display_name} is required")
        
        return errors
    
    # ========== FORMAT/TYPE RULES ==========
    
    def _check_date_formats(self, invoice: Invoice) -> List[str]:
        """Validate date formats and reasonable ranges."""
        errors = []
        
        # Check invoice_date
        if invoice.invoice_date:
            date_error = self._validate_date(invoice.invoice_date, 'Invoice date')
            if date_error:
                errors.append(date_error)
        
        # Check due_date
        if invoice.due_date:
            date_error = self._validate_date(invoice.due_date, 'Due date')
            if date_error:
                errors.append(date_error)
        
        return errors
    
    def _validate_date(self, date_str: str, field_name: str) -> str:
        """Validate a single date string."""
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            
            # Check reasonable range (not too old, not in future)
            year = date_obj.year
            current_year = datetime.now().year
            
            if year < 2000 or year > current_year + 1:
                return f"invalid_date: {field_name} is outside reasonable range"
            
        except ValueError:
            return f"invalid_date: {field_name} has invalid format (expected YYYY-MM-DD)"
        
        return None
    
    def _check_currency_format(self, invoice: Invoice) -> List[str]:
        """Check currency code is valid."""
        errors = []
        
        if invoice.currency:
            if invoice.currency not in self.ALLOWED_CURRENCIES:
                errors.append(
                    f"invalid_currency: '{invoice.currency}' not in allowed list "
                    f"{self.ALLOWED_CURRENCIES}"
                )
        
        return errors
    
    def _check_numeric_values(self, invoice: Invoice) -> List[str]:
        """Check that numeric fields are valid numbers."""
        errors = []
        
        numeric_fields = ['net_total', 'tax_amount', 'gross_total']
        
        for field_name in numeric_fields:
            value = getattr(invoice, field_name)
            if value is not None:
                try:
                    float_val = float(value)
                    if float_val != float_val:  # Check for NaN
                        errors.append(f"invalid_number: {field_name} is not a valid number")
                except (ValueError, TypeError):
                    errors.append(f"invalid_number: {field_name} must be a number")
        
        return errors
    
    # ========== BUSINESS LOGIC RULES ==========
    
    def _check_totals_calculation(self, invoice: Invoice) -> List[str]:
        """Verify that net_total + tax_amount ≈ gross_total."""
        errors = []
        
        if all([invoice.net_total is not None, 
                invoice.tax_amount is not None, 
                invoice.gross_total is not None]):
            
            try:
                calculated_total = float(invoice.net_total) + float(invoice.tax_amount)
                actual_total = float(invoice.gross_total)
                
                difference = abs(calculated_total - actual_total)
                
                if difference > self.TOLERANCE:
                    errors.append(
                        f"totals_mismatch: net_total + tax_amount ({calculated_total:.2f}) "
                        f"!= gross_total ({actual_total:.2f}), difference: {difference:.2f}"
                    )
            except (ValueError, TypeError):
                pass  # Already caught by numeric validation
        
        return errors
    
    def _check_line_items_sum(self, invoice: Invoice) -> List[str]:
        """Verify that sum of line items equals net_total."""
        errors = []
        
        if invoice.line_items and invoice.net_total is not None:
            try:
                line_items_sum = sum(
                    float(item.get('line_total', 0)) 
                    for item in invoice.line_items
                )
                net_total = float(invoice.net_total)
                
                difference = abs(line_items_sum - net_total)
                
                if difference > self.TOLERANCE:
                    errors.append(
                        f"line_items_mismatch: sum of line items ({line_items_sum:.2f}) "
                        f"!= net_total ({net_total:.2f}), difference: {difference:.2f}"
                    )
            except (ValueError, TypeError, KeyError):
                errors.append("invalid_line_items: line items contain invalid data")
        
        return errors
    
    def _check_date_ordering(self, invoice: Invoice) -> List[str]:
        """Verify that due_date >= invoice_date."""
        errors = []
        
        if invoice.invoice_date and invoice.due_date:
            try:
                inv_date = datetime.strptime(invoice.invoice_date, '%Y-%m-%d')
                due_date = datetime.strptime(invoice.due_date, '%Y-%m-%d')
                
                if due_date < inv_date:
                    errors.append(
                        f"invalid_date_order: due_date ({invoice.due_date}) "
                        f"is before invoice_date ({invoice.invoice_date})"
                    )
            except ValueError:
                pass  # Already caught by date format validation
        
        return errors
    
    def _check_positive_amounts(self, invoice: Invoice) -> List[str]:
        """Check that all monetary amounts are non-negative."""
        errors = []
        
        amount_fields = [
            ('net_total', 'Net total'),
            ('tax_amount', 'Tax amount'),
            ('gross_total', 'Gross total'),
        ]
        
        for field_name, display_name in amount_fields:
            value = getattr(invoice, field_name)
            if value is not None:
                try:
                    if float(value) < 0:
                        errors.append(f"negative_amount: {display_name} cannot be negative")
                except (ValueError, TypeError):
                    pass  # Already caught by numeric validation
        
        return errors
    
    # ========== ANOMALY DETECTION RULES ==========
    
    def _check_duplicate_invoice(self, invoice: Invoice) -> List[str]:
        """Check for duplicate invoices based on invoice_number + seller + date."""
        errors = []
        
        if all([invoice.invoice_number, invoice.seller_name, invoice.invoice_date]):
            # Create unique key
            key = f"{invoice.invoice_number}|{invoice.seller_name}|{invoice.invoice_date}"
            
            if key in self.seen_invoices:
                errors.append(
                    f"duplicate_invoice: Invoice {invoice.invoice_number} from "
                    f"{invoice.seller_name} on {invoice.invoice_date} appears multiple times"
                )
            else:
                self.seen_invoices.add(key)
        
        return errors
    
    def _check_reasonable_amounts(self, invoice: Invoice) -> List[str]:
        """Check if amounts are within reasonable bounds (warning, not error)."""
        warnings = []
        
        if invoice.gross_total is not None:
            try:
                amount = float(invoice.gross_total)
                
                if amount > self.MAX_AMOUNT:
                    warnings.append(
                        f"high_amount: Gross total ({amount:.2f}) exceeds "
                        f"threshold ({self.MAX_AMOUNT})"
                    )
                
                if amount == 0:
                    warnings.append("zero_amount: Gross total is zero")
                    
            except (ValueError, TypeError):
                pass
        
        return warnings


def main():
    """Test validator with sample data."""
    import json
    
    # Load extracted invoices
    with open('extracted_invoices.json', 'r') as f:
        invoices = json.load(f)
    
    validator = InvoiceValidator()
    results = validator.validate_batch(invoices)
    
    # Save results
    with open('validation_report.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Print summary
    summary = results['summary']
    print("\n=== Validation Summary ===")
    print(f"Total invoices: {summary['total_invoices']}")
    print(f"Valid: {summary['valid_invoices']}")
    print(f"Invalid: {summary['invalid_invoices']}")
    print("\nTop errors:")
    for error, count in sorted(summary['error_counts'].items(), 
                               key=lambda x: x[1], reverse=True)[:5]:
        print(f"  {error}: {count}")


if __name__ == '__main__':
    main()