"""API routes for FormForge AI"""
import logging
import os
import shutil
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Query
from sqlalchemy.orm import Session

from app.config import UPLOAD_PATH, OUTPUT_PATH, MAX_FILE_SIZE
from app.database import get_db
from app.models.form import Form
from app.schemas.form_schema import (
    FormResponse,
    FormListResponse,
    UploadResponse,
    ExtractRequest,
    ExtractResponse
)
from app.services.ocr import ocr_service
from app.services.ai import ai_service
from app.services.parser import parser_service
from app.services.export import export_service
from app.utils import allowed_file, generate_filename, save_json, get_file_info


logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api", tags=["forms"])

# Ensure upload/output directories exist
UPLOAD_PATH.mkdir(parents=True, exist_ok=True)
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)


@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload an image or PDF file for processing
    
    Args:
        file: Uploaded file
    
    Returns:
        Upload status and file information
    
    Raises:
        HTTPException: If file type not allowed or file too large
    """
    try:
        # Validate file
        if not allowed_file(file.filename):
            raise HTTPException(
                status_code=400,
                detail=f"File type not allowed. Allowed types: {', '.join(allowed_file.__doc__)}"
            )
        
        # Check file size
        content = await file.read()
        file_size = len(content)
        
        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size: {MAX_FILE_SIZE / 1024 / 1024}MB"
            )
        
        # Generate unique filename
        unique_filename = generate_filename(file.filename)
        file_path = UPLOAD_PATH / unique_filename
        
        # Save file
        with open(file_path, "wb") as f:
            f.write(content)
        
        logger.info(f"File uploaded successfully: {unique_filename} ({file_size} bytes)")
        
        return UploadResponse(
            filename=unique_filename,
            filepath=str(file_path),
            size=file_size,
            message="File uploaded successfully"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@router.post("/extract", response_model=ExtractResponse)
async def extract_form_data(
    request: ExtractRequest,
    db: Session = Depends(get_db)
):
    """
    Extract structured data from an uploaded image using OCR and AI
    
    Args:
        request: Extract request containing filename and optional custom prompt
        db: Database session
    
    Returns:
        Extracted form data with id, raw text, and structured JSON
    
    Raises:
        HTTPException: If file not found or extraction fails
    """
    try:
        file_path = UPLOAD_PATH / request.filename
        
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"File not found: {request.filename}"
            )
        
        logger.info(f"Starting extraction for: {request.filename}")
        
        # Step 1: Extract text using OCR
        logger.debug("Running OCR...")
        raw_text = ocr_service.extract_text(str(file_path))
        
        if not raw_text:
            raise HTTPException(
                status_code=400,
                detail="No text detected in image. Please upload a clearer image."
            )
        
        logger.debug(f"OCR extracted {len(raw_text)} characters")
        
        # Step 2: Process with AI to get structured data
        logger.debug("Processing with AI...")
        try:
            extracted_data = ai_service.extract_structured_data(
                raw_text,
                custom_prompt=request.custom_prompt
            )
        except ConnectionError:
            raise HTTPException(
                status_code=503,
                detail="AI service (Ollama) is not available. Please ensure Ollama is running."
            )
        except TimeoutError:
            raise HTTPException(
                status_code=504,
                detail="AI service request timed out. Please try again."
            )
        except Exception as e:
            logger.error(f"AI processing error: {e}")
            # Continue with empty JSON if AI fails
            extracted_data = {}
        
        logger.debug(f"AI extracted data keys: {list(extracted_data.keys())}")
        
        # Step 3: Validate and clean JSON
        is_valid, cleaned_data = parser_service.validate_json(extracted_data)
        if not is_valid:
            cleaned_data = extracted_data if isinstance(extracted_data, dict) else {}
        
        # Step 4: Sanitize data
        cleaned_data = parser_service.sanitize_values(cleaned_data)
        
        # Step 5: Save to database
        form_record = Form(
            filename=request.filename,
            raw_text=raw_text,
            json_data=cleaned_data
        )
        db.add(form_record)
        db.commit()
        db.refresh(form_record)
        
        logger.info(f"Record saved with id: {form_record.id}")
        
        # Step 6: Save JSON output
        output_filename = Path(request.filename).stem + ".json"
        output_path = OUTPUT_PATH / output_filename
        save_json(cleaned_data, str(output_path))
        
        return ExtractResponse(
            id=form_record.id,
            filename=request.filename,
            raw_text=raw_text,
            json_data=cleaned_data,
            created_at=form_record.created_at
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during extraction: {e}")
        raise HTTPException(status_code=500, detail=f"Extraction error: {str(e)}")


@router.get("/records", response_model=FormListResponse)
async def get_all_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Retrieve all extracted form records with pagination
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session
    
    Returns:
        List of all form records
    """
    try:
        records = db.query(Form).offset(skip).limit(limit).all()
        total = db.query(Form).count()
        
        logger.info(f"Retrieved {len(records)} records (total: {total})")
        
        return FormListResponse(
            total=total,
            records=[FormResponse.from_orm(record) for record in records]
        )
    
    except Exception as e:
        logger.error(f"Error retrieving records: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving records: {str(e)}")


@router.get("/record/{record_id}", response_model=FormResponse)
async def get_record(
    record_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve a specific form record by ID
    
    Args:
        record_id: ID of the form record
        db: Database session
    
    Returns:
        The form record with extracted data
    
    Raises:
        HTTPException: If record not found
    """
    try:
        record = db.query(Form).filter(Form.id == record_id).first()
        
        if not record:
            raise HTTPException(
                status_code=404,
                detail=f"Record not found: {record_id}"
            )
        
        logger.info(f"Retrieved record: {record_id}")
        
        return FormResponse.from_orm(record)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving record: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving record: {str(e)}")


@router.delete("/record/{record_id}")
async def delete_record(
    record_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a form record by ID
    
    Args:
        record_id: ID of the form record to delete
        db: Database session
    
    Returns:
        Deletion confirmation
    
    Raises:
        HTTPException: If record not found
    """
    try:
        record = db.query(Form).filter(Form.id == record_id).first()
        
        if not record:
            raise HTTPException(
                status_code=404,
                detail=f"Record not found: {record_id}"
            )
        
        # Delete associated files if needed
        filename = Path(record.filename).stem
        json_file = OUTPUT_PATH / f"{filename}.json"
        if json_file.exists():
            json_file.unlink()
        
        # Delete record from database
        db.delete(record)
        db.commit()
        
        logger.info(f"Deleted record: {record_id}")
        
        return {
            "status": "success",
            "message": f"Record {record_id} deleted successfully",
            "id": record_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting record: {e}")
        raise HTTPException(status_code=500, detail=f"Error deleting record: {str(e)}")


@router.get("/export/json")
async def export_json(
    output_format: str = Query("json"),
    db: Session = Depends(get_db)
):
    """
    Export all records as JSON
    
    Args:
        output_format: Format for export (json)
        db: Database session
    
    Returns:
        Exported data
    """
    try:
        records = db.query(Form).all()
        record_dicts = [record.to_dict() for record in records]
        
        result = export_service.export_to_json(record_dicts)
        
        logger.info(f"Exported {len(records)} records as JSON")
        
        return result
    
    except Exception as e:
        logger.error(f"Error exporting to JSON: {e}")
        raise HTTPException(status_code=500, detail=f"Export error: {str(e)}")


@router.get("/export/csv")
async def export_csv(
    db: Session = Depends(get_db)
):
    """
    Export all records as CSV
    
    Args:
        db: Database session
    
    Returns:
        Export status and file path
    """
    try:
        records = db.query(Form).all()
        record_dicts = [record.to_dict() for record in records]
        
        output_path = str(OUTPUT_PATH / "export.csv")
        result = export_service.export_to_csv(record_dicts, output_path)
        
        logger.info(f"Exported {len(records)} records as CSV")
        
        return result
    
    except Exception as e:
        logger.error(f"Error exporting to CSV: {e}")
        raise HTTPException(status_code=500, detail=f"Export error: {str(e)}")


@router.post("/batch-export")
async def batch_export(
    formats: Optional[List[str]] = Query(["json", "csv"]),
    db: Session = Depends(get_db)
):
    """
    Export all records to multiple formats
    
    Args:
        formats: List of formats to export (json, csv, jsonl)
        db: Database session
    
    Returns:
        Export results for all formats
    """
    try:
        records = db.query(Form).all()
        record_dicts = [record.to_dict() for record in records]
        
        result = export_service.batch_export(
            record_dicts,
            str(OUTPUT_PATH),
            formats=formats
        )
        
        logger.info(f"Batch exported {len(records)} records to formats: {formats}")
        
        return result
    
    except Exception as e:
        logger.error(f"Error in batch export: {e}")
        raise HTTPException(status_code=500, detail=f"Export error: {str(e)}")
