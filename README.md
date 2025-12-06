# Invoice QC Service

> Professional-grade Invoice Extraction and Quality Control System

A comprehensive solution for extracting structured data from invoice PDFs and validating them against business rules. Built with Python, FastAPI, and modern web technologies.

##  Table of Contents

- [Overview](#overview)
- [Features Completed](#features-completed)
- [Schema & Validation Design](#schema--validation-design)
- [Architecture](#architecture)
- [Setup & Installation](#setup--installation)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [AI Usage Notes](#ai-usage-notes)
- [Integration Guide](#integration-guide)
- [Assumptions & Limitations](#assumptions--limitations)
- [Demo Video](#demo-video)

---

## 🎯 Overview

This system provides end-to-end invoice quality control capabilities:

1. **PDF Extraction** - Intelligently extracts structured data from invoice PDFs
2. **Validation Engine** - Applies comprehensive business rules and data quality checks
3. **CLI Tool** - Command-line interface for batch processing
4. **REST API** - FastAPI-based HTTP endpoints for integration
5. **Web Console** - Modern UI for interactive validation and review

### Components Completed

✅ **Core Features (100%)**
- PDF extraction module with pdfplumber
- 15-field invoice schema
- 10+ validation rules across 4 categories
- Comprehensive CLI with 3 commands

✅ **API (100%)**
- FastAPI application with 4 endpoints
- JSON validation endpoint
- PDF upload and processing endpoint
- Health check and stats endpoints

✅ **Frontend**
- Modern React+Vite based QC Console with tailwindcss v@3
- Drag-and-drop PDF upload
- JSON paste validation
- Interactive results table with filtering
- Detailed invoice viewer
- Export functionality

✅ **Production Ready**
- Docker containerization
- Environment configuration
- Comprehensive error handling
- Logging throughout

---

## 📊 Schema & Validation Design

### Invoice Schema (15 Fields)

The system extracts and validates the following fields from invoices:

| Field | Type | Required | Description | Rationale |
|-------|------|----------|-------------|-----------|
| `invoice_number` | string | ✅ | Unique invoice identifier | Essential for tracking and duplicate detection |
| `invoice_date` | date | ✅ | Date invoice was issued | Required for aging analysis and date validation |
| `due_date` | date | ✅ | Payment due date | Critical for payment processing and late fees |
| `seller_name` | string | ✅ | Name of selling company | Required party information |
| `seller_address` | string | ❌ | Seller's address | Useful but not always present |
| `seller_tax_id` | string | ❌ | Seller VAT/Tax ID | Important for tax compliance |
| `buyer_name` | string | ✅ | Name of buying company | Required party information |
| `buyer_address` | string | ❌ | Buyer's address | Useful but not always present |
| `buyer_tax_id` | string | ❌ | Buyer VAT/Tax ID | Important for tax compliance |
| `currency` | string | ✅ | Currency code (EUR, USD, etc.) | Essential for financial calculations |
| `net_total` | number | ✅ | Total before tax | Core financial field |
| `tax_amount` | number | ✅ | Total tax amount | Required for tax verification |
| `gross_total` | number | ✅ | Total including tax | Final amount for payment |
| `payment_terms` | string | ❌ | Payment terms/conditions | Useful context |
| `line_items` | array | ❌ | Individual invoice line items | Detailed breakdown when available |

**Design Rationale:**
- **15 fields** exceed the minimum requirement (8-10) for comprehensive invoice representation
- **Line items included** with structure: description, quantity, unit_price, line_total
- Balance between completeness and practical extraction from real-world PDFs
- Required fields focus on core business needs (identification, parties, financial data)
- Optional fields capture additional context when available

### Validation Rules (10+ Rules)

#### 1. Completeness Rules (3 rules)

| Rule | Description | Rationale |
|------|-------------|-----------|
| **Required Fields Check** | `invoice_number`, `invoice_date`, `seller_name`, `buyer_name`, `currency`, `net_total`, `tax_amount`, `gross_total` must be present | Without these core fields, an invoice cannot be processed or paid |
| **Date Presence** | Both `invoice_date` and `due_date` must exist | Dates are critical for payment timing and financial reporting |
| **Financial Fields** | All monetary fields must be present and numeric | Cannot process payments without complete financial data |

#### 2. Format/Type Rules (3 rules)

| Rule | Description | Rationale |
|------|-------------|-----------|
| **Date Format** | Dates must be valid YYYY-MM-DD and within reasonable range (2000-2026) | Prevents processing errors and catches OCR mistakes |
| **Currency Code** | Currency must be in allowed list: EUR, USD, GBP, INR | Ensures system can handle the currency for payments |
| **Numeric Values** | All monetary fields must be valid numbers, not NaN or text | Prevents calculation errors downstream |

#### 3. Business Logic Rules (4 rules)

| Rule | Description | Rationale |
|------|-------------|-----------|
| **Totals Calculation** | `net_total + tax_amount ≈ gross_total` (tolerance: 0.02) | Catches arithmetic errors and ensures invoice integrity |
| **Line Items Sum** | If line items present, their sum must ≈ `net_total` | Validates detailed breakdown matches summary |
| **Date Ordering** | `due_date` must be >= `invoice_date` | Logically impossible to have due date before invoice date |
| **Positive Amounts** | All monetary amounts must be >= 0 | Negative invoices require special handling (credit notes) |

#### 4. Anomaly Detection Rules (2 rules)

| Rule | Description | Rationale |
|------|-------------|-----------|
| **Duplicate Detection** | No duplicate invoices (same `invoice_number` + `seller_name` + `invoice_date`) | Prevents double payment and identifies data quality issues |
| **Reasonable Amounts** | `gross_total` should not exceed configurable threshold (default: 1M) | Flags unusually high invoices for review (warning, not error) |

**Total: 12 validation rules** across 4 categories, exceeding the 6-rule minimum requirement.

---

##  Architecture

### Project Structure

```
invoice-qc-service/
├── invoice_qc/              # Core extraction & validation logic
│   ├── __init__.py
│   ├── extractor.py         # PDF extraction with pdfplumber
│   ├── validator.py         # Validation engine
│   ├── models.py            # Data models & schemas
│   ├── cli.py               # Command-line interface
│   └── utils.py             # Helper functions
│
├── api/                     # FastAPI application
│   ├── __init__.py
│   ├── main.py              # FastAPI app & configuration
│   └── routes.py            # API endpoints
│
├── frontend-react/                # Web-based QC Console
│   ├── src(components, services, utils)           # Main UI
│   ├── tailwind.config.js           # Styling    
│   └── vite.config.js           
│
├── tests/                   # Unit tests (optional)
│   └── test_validator.py
│
├── pdfs/                    # Sample invoice PDFs (place here)
├── ai-notes/                # AI usage documentation
│
├── requirements.txt         # Python dependencies
├── Dockerfile               # Container definition
├── docker-compose.yml       # Multi-container setup
├── .env.example             # Environment template
├── .gitignore
└── README.md                # This file
```

### System Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                       INPUT SOURCES                          │
├─────────────────────────────────────────────────────────────┤
│  📄 PDF Files          📋 JSON Data          🌐 API Calls   │
└───────────────┬──────────────┬──────────────────┬───────────┘
                │              │                  │
                ▼              ▼                  ▼
    ┌───────────────────────────────────────────────────┐
    │         EXTRACTION MODULE (extractor.py)          │
    │  • pdfplumber for text extraction                 │
    │  • Multi-pattern regex matching                   │
    │  • Fallback strategies for missing fields         │
    │  • Line item parsing                              │
    └───────────────┬───────────────────────────────────┘
                    │
                    ▼ Structured JSON
    ┌───────────────────────────────────────────────────┐
    │         VALIDATION ENGINE (validator.py)          │
    │  • Schema validation                              │
    │  • 12 business rules                              │
    │  • Duplicate detection                            │
    │  • Error aggregation & reporting                  │
    └───────────────┬───────────────────────────────────┘
                    │
                    ▼ Validation Results
    ┌───────────────────────────────────────────────────┐
    │                  OUTPUT INTERFACES                 │
    ├───────────────────────────────────────────────────┤
    │  🖥️  CLI          🔌 REST API        🌐 Web UI   │
    │  • Extract       • /validate-json    • Upload     │
    │  • Validate      • /extract-pdfs     • Review     │
    │  • Full-run      • /health           • Export     │
    └───────────────────────────────────────────────────┘
```

### Component Descriptions

#### 1. Extraction Module (`invoice_qc/extractor.py`)

**Purpose:** Convert unstructured PDF invoices into structured JSON data.

**Key Features:**
- Uses `pdfplumber` for robust PDF text extraction
- Multi-pattern regex matching for each field type
- Fallback strategies when primary patterns fail
- Date normalization to ISO format (YYYY-MM-DD)
- Currency detection from symbols and codes
- Table parsing for line items
- Error handling with graceful degradation

**Design Decisions:**
- Multiple regex patterns per field improve extraction accuracy
- Heuristic-based approach handles varying invoice layouts
- Returns `null` for missing fields rather than failing completely
- Preserves source filename for traceability

#### 2. Validation Core (`invoice_qc/validator.py`)

**Purpose:** Apply business rules and data quality checks to extracted invoices.

**Key Features:**
- 12 validation rules across 4 categories
- Configurable tolerance for financial calculations (default: 0.02)
- Per-invoice and batch-level validation
- Detailed error messages with context
- Duplicate detection using composite keys
- Warning vs. error distinction

**Design Decisions:**
- Validator is stateless except for duplicate tracking
- Rules are clearly separated by category
- Error messages include actual vs. expected values
- Configurable thresholds allow environment-specific tuning

#### 3. CLI Tool (`invoice_qc/cli.py`)

**Purpose:** Provide command-line access for batch processing and automation.

**Commands:**
```bash
# Extract only
python -m invoice_qc.cli extract --pdf-dir pdfs --output extracted.json

# Validate only  
python -m invoice_qc.cli validate --input extracted.json --report report.json

# Full pipeline
python -m invoice_qc.cli full-run --pdf-dir pdfs --report report.json
```

**Features:**
- Colorized console output
- Progress indicators
- Summary statistics
- Exit codes for automation (0=success, 1=validation failures)
- JSON reports for downstream processing

#### 4. REST API (`api/main.py`, `api/routes.py`)

**Purpose:** Enable integration with other systems via HTTP.

**Endpoints:**

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/validate-json` | Validate invoice JSON |
| POST | `/extract-and-validate-pdfs` | Upload PDFs, extract & validate |
| GET | `/stats` | Usage statistics |

**Features:**
- CORS enabled for web frontend
- Multipart file upload support
- Comprehensive error handling
- Automatic API documentation at `/docs`

#### 5. Web Console (`frontend/`)

**Purpose:** Interactive UI for manual QC and review.

**Features:**
- Drag-and-drop PDF upload
- JSON paste validation
- Real-time validation results
- Summary dashboard with key metrics
- Filterable invoice table
- Detailed invoice viewer modal
- Export validation reports
- API connection status indicator

**Technology:**
- React+Vite
- Tailwindcss@3
- Responsive design
- RESTful API integration

---

## 🚀 Setup & Installation

### Prerequisites

- **Python 3.9+** (tested with 3.11)
- **pip** package manager
- **Virtual environment** (recommended)

### Quick Start

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/invoice-qc-service.git
cd invoice-qc-service
```

2. **Create virtual environment**
```bash
python -m venv venv

# On Windows
source venv/Scripts/activate

# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Download sample PDFs**

Download invoices from the provided SharePoint link and place them in the `pdfs/` directory.

5. **Verify installation**
```bash
python -m invoice_qc.cli --help
```

### Docker Installation (Alternative)

```bash
# Build and run with Docker Compose
docker-compose up -d

# API will be available at http://localhost:8000
# Frontend at http://localhost:5173
```

---

## 📖 Usage

### CLI Usage

#### Extract PDFs Only

```bash
python -m invoice_qc.cli extract \
  --pdf-dir pdfs \
  --output extracted_invoices.json
```

**Output:**
```
==================================================
EXTRACTION COMPLETE
==================================================
Total invoices extracted: 10
Output file: extracted_invoices.json
```

#### Validate Extracted Data Only

```bash
python -m invoice_qc.cli validate \
  --input extracted_invoices.json \
  --report validation_report.json
```

**Output:**
```
==================================================
VALIDATION SUMMARY
==================================================
Total invoices: 10
✅ Valid: 7
❌ Invalid: 3

Top Error Types:
  • missing_field: 5
  • totals_mismatch: 2
  • invalid_date: 1

Detailed report: validation_report.json
```

#### Full Pipeline (Extract + Validate)

```bash
python -m invoice_qc.cli full-run \
  --pdf-dir pdfs \
  --report validation_report.json
```

**Output:**
```
[1/2] EXTRACTION PHASE
==================================================
✓ Extracted 10 invoices

[2/2] VALIDATION PHASE
==================================================

==================================================
FINAL RESULTS
==================================================
Total invoices processed: 10
✅ Valid: 7 (70.0%)
❌ Invalid: 3 (30.0%)

Error Breakdown:
  • missing_field: 5 (50.0%)
  • totals_mismatch: 2 (20.0%)
  • invalid_date: 1 (10.0%)

📄 Full report: validation_report.json
==================================================
```

### API Usage

#### Start the API Server

```bash
uvicorn api.main:app --reload

# API runs at http://localhost:8000
# Documentation at http://localhost:8000/docs
```

#### Validate JSON (curl)

```bash
curl -X POST "http://localhost:8000/validate-json" \
  -H "Content-Type: application/json" \
  -d '{
    "invoices": [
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
      }
    ]
  }'
```

#### Upload and Process PDFs (curl)

```bash
curl -X POST "http://localhost:8000/extract-and-validate-pdfs" \
  -F "files=@pdfs/invoice1.pdf" \
  -F "files=@pdfs/invoice2.pdf"
```

#### Health Check

```bash
curl http://localhost:8000/health

# Response: {"status": "ok", "service": "invoice-qc-api", "version": "1.0.0"}
```

### Frontend Usage

1. **Start the API** (if not already running):
```bash
uvicorn api.main:app --reload
```

2. **Serve the frontend**:
```bash
# Simple Python HTTP server
python -m http.server 5173 --directory frontend

# Or use any other static file server
```

3. **Open in browser**: http://localhost:5173

4. **Use the interface**:
   - **Tab 1 - Upload PDFs**: Drag & drop PDF files or click to browse
   - **Tab 2 - Validate JSON**: Paste invoice JSON directly
   - Review results in the interactive table
   - Click "View Details" for individual invoice inspection
   - Use "Show Invalid Only" to filter results
   - Export reports as JSON

---

## 🔌 API Documentation

### POST /validate-json

Validate a list of invoice JSON objects.

**Request Body:**
```json
{
  "invoices": [
    {
      "invoice_number": "INV-001",
      "invoice_date": "2024-01-10",
      "due_date": "2024-01-25",
      "seller_name": "ACME GmbH",
      "buyer_name": "Example AG",
      "currency": "EUR",
      "net_total": 1000.00,
      "tax_amount": 190.00,
      "gross_total": 1190.00
    }
  ]
}
```

**Response:**
```json
{
  "summary": {
    "total_invoices": 1,
    "valid_invoices": 1,
    "invalid_invoices": 0,
    "error_counts": {}
  },
  "results": [
    {
      "invoice_id": "INV-001",
      "is_valid": true,
      "errors": [],
      "warnings": []
    }
  ]
}
```

### POST /extract-and-validate-pdfs

Upload PDF files, extract data, and validate.

**Request:** `multipart/form-data` with PDF files

**Response:**
```json
{
  "extracted_invoices": [...],
  "validation": {
    "summary": {...},
    "results": [...]
  }
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "ok",
  "service": "invoice-qc-api",
  "version": "1.0.0"
}
```

---

## AI Usage Notes

### Tools Used

I used **Claude AI (Anthropic)** Moderate use throughout this project for:

1. **Initial Architecture Design** (~20% AI, 80% human refinement)
   - Generated initial project structure
   - Suggested FastAPI patterns
   - **Human refinement:** Reorganized modules for better separation of concerns

2. **Regex Pattern Generation** (~60% AI, 40% human)
   - AI suggested regex patterns for invoice field extraction
   - **AI Issue:** Initially suggested overly specific patterns that failed on varied formats
   - **Human fix:** Created fallback pattern arrays with progressive specificity

3. **FastAPI Route Scaffolding** (~30% AI, 70% human)
   - AI generated endpoint structure and Pydantic models
   - **Human additions:** Error handling, CORS configuration, file upload validation

4. **CSS Styling** (~80% AI, 20% human)
   - AI generated modern gradient design and responsive layouts
   - **Human tweaks:** Color scheme adjustments, spacing refinements

5. **Documentation** (~50% AI, 50% human)
   - AI helped structure README sections
   - **Human contribution:** All design rationales, architecture explanations, usage examples

### AI Limitations Encountered

#### Example 1: Date Parsing Logic

**AI Suggestion:**
```python
def parse_date(date_str):
    return datetime.strptime(date_str, '%Y-%m-%d')
```

**Problem:** Fails on common date formats like "10/01/2024", "01-10-2024"

**My Solution:**
```python
def _extract_and_normalize_date(self, text: str, field_type: str) -> Optional[str]:
    date_str = self._extract_field(text, field_type)
    if not date_str:
        return None
    
    # Try multiple date formats
    for fmt in ['%d/%m/%Y', '%m/%d/%Y', '%d-%m-%Y', '%Y-%m-%d', '%d.%m.%Y']:
        try:
            date_obj = datetime.strptime(date_str, fmt)
            return date_obj.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    return date_str  # Return as-is if can't parse
```

#### Example 2: Validation Rule Order

**AI Suggestion:** Run all validation rules simultaneously

**Problem:** This causes cascading errors (e.g., if a field is missing, type validation also fails)

**My Solution:** Organized rules in priority order:
1. Completeness checks first
2. Format/type validation second
3. Business logic third (only if data is complete)
4. Anomaly detection last

#### Example 3: Line Item Extraction

**AI Suggestion:** Use complex table detection library

**Problem:** Added heavy dependency for simple invoice tables

**My Solution:** Implemented lightweight heuristic-based approach:
```python
# Look for lines with multiple numbers (qty, price, total)
if re.search(r'\d+\s+[\d,]+\.?\d*\s+[\d,]+\.?\d*', line):
    # Parse as line item
```

### AI Chat Logs

Selected AI conversations are saved in the `ai-notes/` directory:
- `ai-notes/architecture-discussion.md` - Initial design conversation
- `ai-notes/regex-patterns.md` - Field extraction pattern generation
- `ai-notes/validation-logic.md` - Business rule implementation discussion

---

## 🔗 Integration Guide

### How This Could Integrate Into a Larger System

#### 1. Document Processing Pipeline

```
[Document Scanner/Upload] 
        ↓
[Document Classifier] → Invoice detected
        ↓
[Invoice QC Service] ← THIS SYSTEM
        ↓
├─ Valid → [ERP System / Accounting Software]
└─ Invalid → [Manual Review Queue]
```

#### 2. Queue-Based Processing

```python
# Example: RabbitMQ/Celery integration

@celery.task
def process_invoice(pdf_path):
    extractor = InvoiceExtractor()
    validator = InvoiceValidator()
    
    invoice_data = extractor.extract_from_pdf(pdf_path)
    result = validator.validate_single(invoice_data)
    
    if result.is_valid:
        # Send to ERP
        erp_client.create_invoice(invoice_data)
    else:
        # Send to review queue
        review_queue.add(invoice_data, result.errors)
```

#### 3. Microservice Architecture

```yaml
# kubernetes deployment example
apiVersion: apps/v1
kind: Deployment
metadata:
  name: invoice-qc-service
spec:
  replicas: 3
  selector:
    matchLabels:
      app: invoice-qc
  template:
    spec:
      containers:
      - name: api
        image: invoice-qc-service:latest
        ports:
        - containerPort: 8000
        env:
        - name: API_PORT
          value: "8000"
```

#### 4. API Gateway Integration

```
[API Gateway]
    ├─ /invoices/upload → [Invoice QC Service] → /extract-and-validate-pdfs
    ├─ /invoices/validate → [Invoice QC Service] → /validate-json
    └─ /invoices/status → [Status Service]
```

### Extensibility Points

1. **Custom Validation Rules**: Add new rules by extending `InvoiceValidator` class
2. **Additional Extractors**: Support other document formats (Word, Excel) by implementing extractor interface
3. **Database Integration**: Store validation results for analytics
4. **Webhook Notifications**: Alert systems when validation completes
5. **ML Enhancement**: Train models on correction patterns to improve extraction

### Containerization

The provided `Dockerfile` and `docker-compose.yml` enable easy deployment:

```bash
# Build image
docker build -t invoice-qc-service .

# Run container
docker run -p 8000:8000 invoice-qc-service

# Or use docker-compose for full stack
docker-compose up -d
```

---

## Assumptions & Limitations

### Assumptions

1. **Invoice Format**: PDFs contain extractable text (not scanned images)
2. **Language**: Invoices are primarily in English
3. **Currency**: System supports EUR, USD, GBP, INR (easily extensible)
4. **Date Formats**: Common formats handled, but extremely unusual formats may fail
5. **B2B Context**: Designed for business-to-business invoices

### Known Limitations

1. **OCR Not Included**: Scanned/image-based PDFs require preprocessing with OCR
2. **Limited Table Parsing**: Complex multi-page tables may not extract perfectly
3. **No Persistence**: Current implementation doesn't store results in a database
4. **Single Currency Per Invoice**: Multi-currency invoices not supported
5. **Regex-Based Extraction**: Works for structured invoices; struggles with highly unstructured ones

### Language Support

The current implementation supports:
- **English invoices** (standard invoice format)
- **German purchase orders** (Bestellung format)

The system automatically detects the language and adjusts extraction patterns accordingly.

**Note:** The sample PDFs provided were German purchase orders (Bestellungen) rather than traditional invoices. The system successfully extracts:
- Order number (Bestellung AUFNR...)
- Order date (vom...)
- Customer information (Kundenanschrift)
- Line items (Pos., Artikelbeschreibung)
- Amounts (Gesamtwert, MwSt.)

### Future Enhancements

If given more time, I would add:

1. **Machine Learning**: Train extraction models on labeled invoices for better accuracy
2. **OCR Integration**: Add Tesseract/Cloud Vision API for scanned documents
3. **Database Layer**: PostgreSQL for result storage and analytics
4. **User Management**: Authentication and role-based access control
5. **Audit Trail**: Track all changes and validations
6. **Batch Processing**: Handle thousands of invoices efficiently
7. **Advanced Analytics**: Dashboard with trends, error patterns, etc.
8. **Multi-language Support**: Handle invoices in multiple languages
9. **Template Learning**: Learn from corrections to improve future extractions
10. **Integration Tests**: Comprehensive test suite with real invoice samples

### Edge Cases

- **Invoices with credits/refunds**: Currently not distinguished
- **Zero-amount invoices**: Flagged as warning but processed
- **Very old/future dates**: Rejected to prevent data entry errors
- **Unusual currencies**: Will fail validation unless added to allowed list

---

## 🎥 Demo Video

**Video Link:** [Google Drive - Invoice QC Demo](https://drive.google.com/file/d/1v4VUjcqCp3l-PXPR3S3GqGMRpLpXA1CB/view?usp=sharing)

**Video Contents:**
1. Introduction and problem overview (0:00-2:00)
2. Code walkthrough:
   - Extraction module (2:00-5:00)
   - Validation engine (5:00-8:00)
   - CLI tool (8:00-10:00)
   - API endpoints (10:00-13:00)
   - Frontend console (13:00-16:00)
3. Setup demonstration (16:00-18:00)
4. Live demo:
   - CLI full-run (18:00-19:00)
   - API validation (19:00-20:00)
   - Web UI interaction (20:00-22:00)

**Recording Instructions:**
```bash
# 1. Setup environment
source venv/Scripts/activate

# 2. Start API in one terminal
uvicorn api.main:app --reload

# 3. Start frontend in another terminal
npm run dev
python -m http.server 5173 --directory frontend

# 4. Run CLI demo
python -m invoice_qc.cli full-run --pdf-dir pdfs --report demo_report.json
```

---

## Testing

Run tests (if implemented):

```bash
pytest tests/ -v
```

Manual testing checklist:
- [ ] CLI extract command works
- [ ] CLI validate command works  
- [ ] CLI full-run command works
- [ ] API health endpoint responds
- [ ] API validates JSON correctly
- [ ] API processes uploaded PDFs
- [ ] Frontend loads without errors
- [ ] PDF upload works in UI
- [ ] JSON validation works in UI
- [ ] Results display correctly
- [ ] Export function works

---

## Contributing

This is a take-home assignment project. For the assessment, contributions are not applicable.

For future development:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## License

This project is created as a take-home assignment. All rights reserved.

---

## Contact

**Your Name**  
Email: amansinghrajput8287@gmail.com  
GitHub: (https://github.com/aman-singh73/invoice_qc-service-amanSingh)

---

## Acknowledgments

- **Anthropic Claude** for AI assistance in development
- **FastAPI** for the excellent web framework
- **pdfplumber** for PDF extraction capabilities
- Course instructors for the comprehensive assignment brief

---

**Built By Aman for the Software Engineer Intern (Data & Development) role**