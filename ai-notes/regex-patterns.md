# Regex Pattern Generation

## Invoice Number Extraction

### AI Suggestion
```python
r'Invoice Number:?\s*([A-Z0-9-]+)'
```

### Problem
This only works if the label is exactly "Invoice Number". Many invoices use:
- "Invoice No"
- "Invoice #"
- "INV-"
- Just "Invoice" followed by the number

### My Solution
```python
PATTERNS = {
    'invoice_number': [
        r'Invoice\s*(?:Number|No|#):?\s*([A-Z0-9\-]+)',
        r'Invoice\s*([A-Z0-9\-]+)',
        r'INV[:\-\s]*([A-Z0-9\-]+)',
    ]
}
```

Multiple patterns with progressive fallback improve extraction success rate significantly.

## Amount Extraction

### AI Suggestion
```python
r'Total:?\s*\$?([\d,]+\.?\d*)'
```

### Problems
1. Hardcoded $ symbol
2. Doesn't handle European format (1.000,00)
3. No handling of "Grand Total", "Amount Due", etc.

### My Solution
```python
def _extract_gross_total(self, text: str) -> Optional[float]:
    patterns = [
        r'(?:Total|Grand\s*Total|Amount\s*Due):?\s*[€$£₹]?\s*([\d,]+\.?\d*)',
        r'Total\s*Amount:?\s*[€$£₹]?\s*([\d,]+\.?\d*)',
    ]
    return self._extract_amount(text, patterns)
```

Generic amount extraction function + multiple patterns + currency symbol flexibility.