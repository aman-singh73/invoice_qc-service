"""
Enhanced Invoice/Purchase Order Extraction Module
Supports both English and German formats.
"""

import re
import pdfplumber
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InvoiceExtractor:
    """Extracts invoice/purchase order data from PDF files."""
    
    def __init__(self, debug=False):
        self.currency_symbols = {
            '€': 'EUR',
            '$': 'USD',
            '£': 'GBP',
            '₹': 'INR',
        }
        self.debug = debug
    
    def extract_from_folder(self, pdf_dir: Path) -> List[Dict[str, Any]]:
        """Extract data from all PDFs in a folder."""
        pdf_dir = Path(pdf_dir)
        if not pdf_dir.exists():
            raise FileNotFoundError(f"Directory not found: {pdf_dir}")
        
        invoices = []
        pdf_files = list(pdf_dir.glob("*.pdf"))
        
        logger.info(f"Found {len(pdf_files)} PDF files in {pdf_dir}")
        
        for pdf_path in pdf_files:
            try:
                logger.info(f"Extracting: {pdf_path.name}")
                invoice_data = self.extract_from_pdf(pdf_path)
                invoice_data['source_file'] = pdf_path.name
                invoices.append(invoice_data)
                
                if self.debug:
                    logger.info(f"Extracted data: {invoice_data}")
                    
            except Exception as e:
                logger.error(f"Error extracting {pdf_path.name}: {e}")
                invoices.append({
                    'source_file': pdf_path.name,
                    'extraction_error': str(e),
                    'invoice_number': None,
                })
        
        return invoices
    
    def extract_from_pdf(self, pdf_path: Path) -> Dict[str, Any]:
        """Extract invoice data from a single PDF."""
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        if self.debug:
            logger.info(f"\n=== Text from {pdf_path.name} ===\n{text[:300]}...\n")
        
        # Detect if it's German format
        is_german = 'Bestellung' in text or 'MwSt' in text
        
        # Extract structured data
        invoice_data = {
            'invoice_number': self._extract_invoice_number(text, is_german),
            'invoice_date': self._extract_invoice_date(text, is_german),
            'due_date': self._extract_due_date(text, is_german),
            'seller_name': self._extract_seller_name(text, is_german),
            'seller_address': self._extract_seller_address(text, is_german),
            'seller_tax_id': self._extract_tax_id(text, is_german),
            'buyer_name': self._extract_buyer_name(text, is_german),
            'buyer_address': self._extract_buyer_address(text, is_german),
            'buyer_tax_id': self._extract_customer_number(text, is_german),
            'currency': 'EUR',  # All these are in EUR
            'net_total': self._extract_net_total(text, is_german),
            'tax_amount': self._extract_tax_amount(text, is_german),
            'gross_total': self._extract_gross_total(text, is_german),
            'payment_terms': self._extract_payment_terms(text, is_german),
            'line_items': self._extract_line_items(text, is_german),
        }
        
        return invoice_data
    
    def _extract_invoice_number(self, text: str, is_german: bool) -> Optional[str]:
        """Extract invoice/order number."""
        if is_german:
            # German: "Bestellung AUFNR34343"
            patterns = [
                r'Bestellung\s+(AUFNR\d+)',
                r'Bestellung\s+([A-Z0-9\-]+)',
            ]
        else:
            patterns = [
                r'Invoice\s*(?:Number|No\.?|#):?\s*([A-Z0-9\-]+)',
                r'Invoice[:\s]+([A-Z0-9\-]+)',
            ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def _extract_invoice_date(self, text: str, is_german: bool) -> Optional[str]:
        """Extract invoice date."""
        if is_german:
            # German: "vom 22.05.2024"
            pattern = r'vom\s+(\d{2}\.\d{2}\.\d{4})'
        else:
            pattern = r'(?:Invoice\s*)?Date:?\s*(\d{1,2}[-/\.]\d{1,2}[-/\.]\d{2,4})'
        
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            date_str = match.group(1)
            return self._normalize_date(date_str)
        
        return None
    
    def _extract_due_date(self, text: str, is_german: bool) -> Optional[str]:
        """Extract due date - for German POs, we'll calculate based on payment terms."""
        if is_german:
            # Extract invoice date and add payment terms
            invoice_date = self._extract_invoice_date(text, is_german)
            if invoice_date:
                # For German format, payment is immediate or calculate from terms
                # For now, use invoice date as due date
                return invoice_date
        else:
            pattern = r'Due\s*Date:?\s*(\d{1,2}[-/\.]\d{1,2}[-/\.]\d{2,4})'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return self._normalize_date(match.group(1))
        
        return None
    
    def _normalize_date(self, date_str: str) -> Optional[str]:
        """Normalize date to YYYY-MM-DD format."""
        formats = [
            '%d.%m.%Y',  # German: 22.05.2024
            '%d/%m/%Y',  # 22/05/2024
            '%m/%d/%Y',  # 05/22/2024
            '%Y-%m-%d',  # 2024-05-22
            '%d-%m-%Y',  # 22-05-2024
        ]
        
        for fmt in formats:
            try:
                date_obj = datetime.strptime(date_str, fmt)
                return date_obj.strftime('%Y-%m-%d')
            except ValueError:
                continue
        
        return date_str
    
    def _extract_seller_name(self, text: str, is_german: bool) -> Optional[str]:
        """Extract seller name."""
        if is_german:
            # First significant company name (before "Bestellung")
            lines = text.split('\n')
            for i, line in enumerate(lines[:10]):
                line = line.strip()
                # Look for company name before "Bestellung"
                if 'Corporation' in line or 'Unternehmen' in line or 'GmbH' in line:
                    return line
                # Or first substantial line
                if len(line) > 5 and i > 0 and line[0].isupper():
                    return line
        else:
            # English format
            lines = text.split('\n')
            for line in lines[:10]:
                if len(line) > 5 and line[0].isupper():
                    return line.strip()
        
        return None
    
    def _extract_seller_address(self, text: str, is_german: bool) -> Optional[str]:
        """Extract seller address."""
        if is_german:
            # Look for address pattern with street and postal code
            match = re.search(r'([A-Za-zäöüÄÖÜß\-\.\s]+str\.\s+\d+,?\s*\d{5}\s+[A-Za-zäöüÄÖÜß]+)', text, re.IGNORECASE)
            if match:
                return match.group(1).replace('\n', ' ').strip()
        
        return None
    
    def _extract_buyer_name(self, text: str, is_german: bool) -> Optional[str]:
        """Extract buyer name."""
        if is_german:
            # German: Look for "Kundenanschrift" section
            match = re.search(r'Kundenanschrift\s+([^\n]+)', text)
            if match:
                return match.group(1).strip()
            
            # Or look for repeated company name
            lines = text.split('\n')
            company_name = None
            for line in lines:
                if 'Unternehmen' in line or 'Corporation' in line:
                    company_name = line.strip()
                    break
            return company_name
        else:
            # English format
            match = re.search(r'(?:Bill\s*To|Customer):?\s*([^\n]+)', text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_buyer_address(self, text: str, is_german: bool) -> Optional[str]:
        """Extract buyer address."""
        if is_german:
            # Look for "Bitte liefern Sie an:" section
            match = re.search(r'Bitte liefern Sie an:\s+[^\n]+\s+([^\n]+)', text)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_customer_number(self, text: str, is_german: bool) -> Optional[str]:
        """Extract customer/buyer tax ID or customer number."""
        if is_german:
            # German: "Unsere Kundennummer 11223344"
            match = re.search(r'Unsere Kundennummer\s+(\d+)', text)
            if match:
                return match.group(1)
            
            # Or "Endkundennummer"
            match = re.search(r'Endkundennummer\s+(\d+)', text)
            if match:
                return match.group(1)
        
        return None
    
    def _extract_tax_id(self, text: str, is_german: bool) -> Optional[str]:
        """Extract VAT/Tax ID."""
        if is_german:
            patterns = [
                r'USt[\-\s]?IdNr\.?:?\s*([A-Z0-9]+)',
                r'Steuernummer:?\s*([0-9/]+)',
            ]
        else:
            patterns = [
                r'VAT\s*(?:ID|No|Number):?\s*([A-Z0-9\-]+)',
                r'Tax\s*ID:?\s*([A-Z0-9\-]+)',
            ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def _extract_net_total(self, text: str, is_german: bool) -> Optional[float]:
        """Extract net total (before tax)."""
        if is_german:
            # German: "Gesamtwert EUR 64,00"
            match = re.search(r'Gesamtwert\s+EUR\s+([\d,]+\.?\d*)', text)
            if match:
                amount_str = match.group(1).replace('.', '').replace(',', '.')
                try:
                    return float(amount_str)
                except ValueError:
                    pass
        else:
            # English format
            match = re.search(r'(?:Subtotal|Net\s*Total):?\s*[€$£]?\s*([\d,]+\.?\d*)', text, re.IGNORECASE)
            if match:
                amount_str = match.group(1).replace(',', '')
                try:
                    return float(amount_str)
                except ValueError:
                    pass
        
        return None
    
    def _extract_tax_amount(self, text: str, is_german: bool) -> Optional[float]:
        """Extract tax amount."""
        if is_german:
            # German: "MwSt. 19,00% EUR 12,16"
            match = re.search(r'MwSt\.\s+[\d,]+%\s+EUR\s+([\d,]+\.?\d*)', text)
            if match:
                amount_str = match.group(1).replace('.', '').replace(',', '.')
                try:
                    return float(amount_str)
                except ValueError:
                    pass
        else:
            # English format
            match = re.search(r'(?:VAT|Tax):?\s*[€$£]?\s*([\d,]+\.?\d*)', text, re.IGNORECASE)
            if match:
                amount_str = match.group(1).replace(',', '')
                try:
                    return float(amount_str)
                except ValueError:
                    pass
        
        return None
    
    def _extract_gross_total(self, text: str, is_german: bool) -> Optional[float]:
        """Extract gross total (including tax)."""
        if is_german:
            # German: "Gesamtwert inkl. MwSt. EUR 76,16"
            match = re.search(r'Gesamtwert inkl\.\s+MwSt\.\s+EUR\s+([\d,]+\.?\d*)', text)
            if match:
                amount_str = match.group(1).replace('.', '').replace(',', '.')
                try:
                    return float(amount_str)
                except ValueError:
                    pass
        else:
            # English format
            match = re.search(r'(?:Total|Grand\s*Total):?\s*[€$£]?\s*([\d,]+\.?\d*)', text, re.IGNORECASE)
            if match:
                amount_str = match.group(1).replace(',', '')
                try:
                    return float(amount_str)
                except ValueError:
                    pass
        
        return None
    
    def _extract_payment_terms(self, text: str, is_german: bool) -> Optional[str]:
        """Extract payment terms."""
        if is_german:
            # German: "0 Tage 2,0% Skonto"
            match = re.search(r'Zahlungsbedingungen\s+([^\n]+)', text)
            if match:
                return match.group(1).strip()
        else:
            match = re.search(r'(?:Payment\s*Terms?|Terms):?\s*([^\n]+)', text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_line_items(self, text: str, is_german: bool) -> List[Dict[str, Any]]:
        """Extract line items."""
        line_items = []
        
        if is_german:
            # German format: Position-based extraction
            lines = text.split('\n')
            in_items = False
            
            for i, line in enumerate(lines):
                # Start of line items section
                if 'Pos.' in line and 'Artikelbeschreibung' in line:
                    in_items = True
                    continue
                
                # End of line items section
                if 'Gesamtwert' in line:
                    break
                
                if in_items:
                    # Check if line starts with a position number
                    if re.match(r'^\d+\s+', line):
                        # Extract description and amount
                        parts = line.split()
                        if len(parts) >= 2:
                            # Description is usually the first few parts
                            description = ' '.join(parts[1:4]) if len(parts) > 4 else ' '.join(parts[1:])
                            
                            # Try to find the total amount (last numeric value)
                            amounts = re.findall(r'([\d,]+\.?\d*)', line)
                            if amounts:
                                try:
                                    # Convert German number format
                                    total_str = amounts[-1].replace('.', '').replace(',', '.')
                                    line_total = float(total_str)
                                    
                                    # Look for quantity in next lines
                                    quantity = 1.0
                                    unit_price = line_total
                                    
                                    # Check if there's quantity info in current or next line
                                    qty_match = re.search(r'(\d+)\s+VE', line)
                                    if qty_match:
                                        quantity = float(qty_match.group(1))
                                        if quantity > 0:
                                            unit_price = line_total / quantity
                                    
                                    line_items.append({
                                        'description': description.strip(),
                                        'quantity': quantity,
                                        'unit_price': unit_price,
                                        'line_total': line_total,
                                    })
                                except (ValueError, ZeroDivisionError):
                                    continue
        
        return line_items


def main():
    """Test extraction on sample PDFs."""
    extractor = InvoiceExtractor(debug=True)
    invoices = extractor.extract_from_folder(Path('pdfs'))
    
    import json
    with open('extracted_invoices.json', 'w', encoding='utf-8') as f:
        json.dump(invoices, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Extracted {len(invoices)} invoices")
    print(f"✓ Saved to: extracted_invoices.json")
    
    # Print summary
    for inv in invoices:
        print(f"\n{inv['source_file']}:")
        print(f"  Number: {inv.get('invoice_number')}")
        print(f"  Date: {inv.get('invoice_date')}")
        print(f"  Buyer: {inv.get('buyer_name')}")
        print(f"  Net: {inv.get('net_total')}")
        print(f"  Tax: {inv.get('tax_amount')}")
        print(f"  Total: {inv.get('gross_total')}")


if __name__ == '__main__':
    main()