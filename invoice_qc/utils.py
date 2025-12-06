"""
Utility functions for the invoice QC system.
"""

import re
from typing import Optional
from datetime import datetime


def normalize_whitespace(text: str) -> str:
    """Normalize whitespace in text."""
    return re.sub(r'\s+', ' ', text).strip()


def safe_float(value: any, default: float = 0.0) -> float:
    """Safely convert value to float."""
    if value is None:
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def format_currency(amount: float, currency: str = 'EUR') -> str:
    """Format amount as currency string."""
    symbols = {
        'EUR': '€',
        'USD': '$',
        'GBP': '£',
        'INR': '₹'
    }
    symbol = symbols.get(currency, currency)
    return f"{symbol}{amount:,.2f}"


def parse_date(date_str: str) -> Optional[datetime]:
    """Parse date string in various formats."""
    if not date_str:
        return None
    
    formats = [
        '%Y-%m-%d',
        '%d/%m/%Y',
        '%m/%d/%Y',
        '%d-%m-%Y',
        '%d.%m.%Y',
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    return None