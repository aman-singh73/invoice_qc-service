"""
Unit tests for the invoice validator.
"""

import pytest
from invoice_qc.validator import InvoiceValidator
from invoice_qc.models import Invoice


def test_valid_invoice():
    """Test validation of a completely valid invoice."""
    validator = InvoiceValidator()
    
    invoice = Invoice(
        invoice_number="INV-001",
        invoice_date="2024-01-10",
        due_date="2024-01-25",
        seller_name="ACME Corp",
        buyer_name="Example Ltd",
        currency="EUR",
        net_total=1000.00,
        tax_amount=190.00,
        gross_total=1190.00
    )
    
    result = validator.validate_single(invoice)
    
    assert result.is_valid == True
    assert len(result.errors) == 0


def test_missing_required_fields():
    """Test validation catches missing required fields."""
    validator = InvoiceValidator()
    
    invoice = Invoice(
        invoice_number="INV-002",
        # Missing invoice_date
        seller_name="ACME Corp",
        # Missing buyer_name
        currency="EUR"
    )
    
    result = validator.validate_single(invoice)
    
    assert result.is_valid == False
    assert any("missing_field" in error for error in result.errors)


def test_totals_mismatch():
    """Test validation catches incorrect totals calculation."""
    validator = InvoiceValidator()
    
    invoice = Invoice(
        invoice_number="INV-003",
        invoice_date="2024-01-10",
        due_date="2024-01-25",
        seller_name="ACME Corp",
        buyer_name="Example Ltd",
        currency="EUR",
        net_total=1000.00,
        tax_amount=190.00,
        gross_total=1500.00  # Incorrect!
    )
    
    result = validator.validate_single(invoice)
    
    assert result.is_valid == False
    assert any("totals_mismatch" in error for error in result.errors)


def test_invalid_currency():
    """Test validation rejects invalid currency codes."""
    validator = InvoiceValidator()
    
    invoice = Invoice(
        invoice_number="INV-004",
        invoice_date="2024-01-10",
        due_date="2024-01-25",
        seller_name="ACME Corp",
        buyer_name="Example Ltd",
        currency="XYZ",  # Invalid
        net_total=1000.00,
        tax_amount=190.00,
        gross_total=1190.00
    )
    
    result = validator.validate_single(invoice)
    
    assert result.is_valid == False
    assert any("invalid_currency" in error for error in result.errors)


def test_date_ordering():
    """Test validation catches due_date before invoice_date."""
    validator = InvoiceValidator()
    
    invoice = Invoice(
        invoice_number="INV-005",
        invoice_date="2024-01-25",
        due_date="2024-01-10",  # Before invoice date!
        seller_name="ACME Corp",
        buyer_name="Example Ltd",
        currency="EUR",
        net_total=1000.00,
        tax_amount=190.00,
        gross_total=1190.00
    )
    
    result = validator.validate_single(invoice)
    
    assert result.is_valid == False
    assert any("invalid_date_order" in error for error in result.errors)


def test_batch_validation():
    """Test batch validation of multiple invoices."""
    validator = InvoiceValidator()
    
    invoices = [
        {
            "invoice_number": "INV-001",
            "invoice_date": "2024-01-10",
            "due_date": "2024-01-25",
            "seller_name": "ACME Corp",
            "buyer_name": "Example Ltd",
            "currency": "EUR",
            "net_total": 1000.00,
            "tax_amount": 190.00,
            "gross_total": 1190.00
        },
        {
            "invoice_number": "INV-002",
            "invoice_date": "2024-01-11",
            # Missing required fields
            "currency": "EUR"
        }
    ]
    
    results = validator.validate_batch(invoices)
    
    assert results['summary']['total_invoices'] == 2
    assert results['summary']['valid_invoices'] == 1
    assert results['summary']['invalid_invoices'] == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])