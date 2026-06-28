"""Pydantic schemas for Form API"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class FormBase(BaseModel):
    """Base form schema"""
    filename: str = Field(..., min_length=1, max_length=255)
    raw_text: str = Field(default="")
    json_data: Optional[Dict[str, Any]] = Field(default_factory=dict)


class FormCreate(FormBase):
    """Schema for creating a form"""
    pass


class FormUpdate(BaseModel):
    """Schema for updating a form"""
    raw_text: Optional[str] = None
    json_data: Optional[Dict[str, Any]] = None


class FormResponse(FormBase):
    """Schema for form response"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class FormListResponse(BaseModel):
    """Schema for list of forms response"""
    total: int
    records: List[FormResponse]


class UploadResponse(BaseModel):
    """Schema for file upload response"""
    filename: str
    filepath: str
    size: int
    message: str


class ExtractRequest(BaseModel):
    """Schema for extract request"""
    filename: str = Field(..., min_length=1)
    custom_prompt: Optional[str] = None


class ExtractResponse(BaseModel):
    """Schema for extraction response"""
    id: int
    filename: str
    raw_text: str
    json_data: Dict[str, Any]
    created_at: datetime


class HealthResponse(BaseModel):
    """Schema for health check response"""
    status: str
    service: str
    database: str
    version: str


class ErrorResponse(BaseModel):
    """Schema for error responses"""
    detail: str
    error_code: Optional[str] = None


__all__ = [
    "FormBase",
    "FormCreate",
    "FormUpdate",
    "FormResponse",
    "FormListResponse",
    "UploadResponse",
    "ExtractRequest",
    "ExtractResponse",
    "HealthResponse",
    "ErrorResponse",
]
