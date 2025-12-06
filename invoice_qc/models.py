"""
Data models and schemas for invoice QC system.
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import date


@dataclass
class LineItem:
    """Represents an invoice line item."""
    description: str
    quantity: float
    unit_price: float
    line_total: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'description': self.description,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'line_total': self.line_total,
        }


@dataclass
class Invoice:
    """Represents an invoice with all fields."""
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    seller_name: Optional[str] = None
    seller_address: Optional[str] = None
    seller_tax_id: Optional[str] = None
    buyer_name: Optional[str] = None
    buyer_address: Optional[str] = None
    buyer_tax_id: Optional[str] = None
    currency: Optional[str] = None
    net_total: Optional[float] = None
    tax_amount: Optional[float] = None
    gross_total: Optional[float] = None
    payment_terms: Optional[str] = None
    line_items: List[Dict[str, Any]] = field(default_factory=list)
    source_file: Optional[str] = None
    extraction_error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'invoice_number': self.invoice_number,
            'invoice_date': self.invoice_date,
            'due_date': self.due_date,
            'seller_name': self.seller_name,
            'seller_address': self.seller_address,
            'seller_tax_id': self.seller_tax_id,
            'buyer_name': self.buyer_name,
            'buyer_address': self.buyer_address,
            'buyer_tax_id': self.buyer_tax_id,
            'currency': self.currency,
            'net_total': self.net_total,
            'tax_amount': self.tax_amount,
            'gross_total': self.gross_total,
            'payment_terms': self.payment_terms,
            'line_items': self.line_items,
            'source_file': self.source_file,
            'extraction_error': self.extraction_error,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Invoice':
        """Create Invoice from dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


@dataclass
class ValidationResult:
    """Result of validating a single invoice."""
    invoice_id: str
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'invoice_id': self.invoice_id,
            'is_valid': self.is_valid,
            'errors': self.errors,
            'warnings': self.warnings,
        }


@dataclass
class ValidationSummary:
    """Summary of validation results for multiple invoices."""
    total_invoices: int
    valid_invoices: int
    invalid_invoices: int
    error_counts: Dict[str, int] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'total_invoices': self.total_invoices,
            'valid_invoices': self.valid_invoices,
            'invalid_invoices': self.invalid_invoices,
            'error_counts': self.error_counts,
        }