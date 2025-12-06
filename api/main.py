"""
FastAPI application entry point.
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List
import tempfile
import shutil
from pathlib import Path

from .routes import router
from invoice_qc import __version__

# Create FastAPI app
app = FastAPI(
    title="Invoice QC API",
    description="Invoice Extraction and Quality Control Service",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Invoice QC API",
        "version": __version__,
        "status": "running",
        "endpoints": {
            "health": "/health",
            "validate_json": "/validate-json",
            "extract_and_validate": "/extract-and-validate-pdfs",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "invoice-qc-api",
        "version": __version__
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)