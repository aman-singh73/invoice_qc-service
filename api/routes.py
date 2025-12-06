"""
API route definitions.
"""

from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from typing import List, Dict, Any
from pydantic import BaseModel
import tempfile
import shutil
from pathlib import Path
import logging

from invoice_qc.extractor import InvoiceExtractor
from invoice_qc.validator import InvoiceValidator

logger = logging.getLogger(__name__)
router = APIRouter()


class InvoiceData(BaseModel):
    """Schema for invoice validation request."""
    invoices: List[Dict[str, Any]]


class ValidationResponse(BaseModel):
    """Schema for validation response."""
    summary: Dict[str, Any]
    results: List[Dict[str, Any]]


@router.post("/validate-json", response_model=ValidationResponse)
async def validate_json(data: InvoiceData):
    """
    Validate a list of invoice JSON objects.
    
    Request body should contain:
    {
        "invoices": [
            {
                "invoice_number": "INV-001",
                "invoice_date": "2024-01-10",
                ...
            }
        ]
    }
    """
    try:
        validator = InvoiceValidator()
        results = validator.validate_batch(data.invoices)
        
        return JSONResponse(content=results, status_code=200)
    
    except Exception as e:
        logger.error(f"Validation error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extract-and-validate-pdfs")
async def extract_and_validate_pdfs(files: List[UploadFile] = File(...)):
    """
    Upload PDF files, extract data, and validate.
    
    Accepts multiple PDF files via multipart/form-data.
    Returns extracted data and validation results.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    # Validate file types
    for file in files:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type: {file.filename}. Only PDF files are allowed."
            )
    
    temp_dir = None
    
    try:
        # Create temporary directory
        temp_dir = Path(tempfile.mkdtemp())
        
        # Save uploaded files
        for file in files:
            file_path = temp_dir / file.filename
            with open(file_path, 'wb') as f:
                shutil.copyfileobj(file.file, f)
        
        logger.info(f"Saved {len(files)} files to {temp_dir}")
        
        # Extract data
        extractor = InvoiceExtractor()
        invoices = extractor.extract_from_folder(temp_dir)
        
        logger.info(f"Extracted {len(invoices)} invoices")
        
        # Validate
        validator = InvoiceValidator()
        validation_results = validator.validate_batch(invoices)
        
        logger.info("Validation complete")
        
        return JSONResponse(content={
            "extracted_invoices": invoices,
            "validation": validation_results
        })
    
    except Exception as e:
        logger.error(f"Error processing PDFs: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # Cleanup temporary directory
        if temp_dir and temp_dir.exists():
            shutil.rmtree(temp_dir)
            logger.info(f"Cleaned up temp directory: {temp_dir}")


@router.get("/stats")
async def get_stats():
    """Get API statistics (placeholder for future implementation)."""
    return {
        "total_validations": 0,
        "total_extractions": 0,
        "uptime": "N/A"
    }