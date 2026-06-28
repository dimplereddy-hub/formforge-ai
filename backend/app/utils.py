"""Utility functions for FormForge AI"""
import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import uuid

from app.config import ALLOWED_EXTENSIONS


logger = logging.getLogger(__name__)


def allowed_file(filename: str) -> bool:
    """
    Check if file extension is allowed
    
    Args:
        filename: Name of the file
    
    Returns:
        True if file extension is allowed, False otherwise
    """
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_filename(original_filename: str) -> str:
    """
    Generate a unique filename to avoid collisions
    
    Args:
        original_filename: Original filename from upload
    
    Returns:
        Unique filename with timestamp and UUID
    """
    ext = Path(original_filename).suffix
    name = Path(original_filename).stem
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    return f"{name}_{timestamp}_{unique_id}{ext}"


def save_json(data: Dict[str, Any], filepath: str) -> bool:
    """
    Save data as JSON file with proper formatting
    
    Args:
        data: Dictionary to save
        filepath: Path to save the JSON file
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Create parent directory if it doesn't exist
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON saved successfully to {filepath}")
        return True
    except Exception as e:
        logger.error(f"Error saving JSON to {filepath}: {e}")
        return False


def load_json(filepath: str) -> Optional[Dict[str, Any]]:
    """
    Load JSON from file
    
    Args:
        filepath: Path to JSON file
    
    Returns:
        Parsed JSON data or None if error
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except Exception as e:
        logger.error(f"Error loading JSON from {filepath}: {e}")
        return None


def format_bytes(bytes_size: int) -> str:
    """
    Format bytes size to human readable format
    
    Args:
        bytes_size: Size in bytes
    
    Returns:
        Formatted size string
    """
    for unit in ["B", "KB", "MB", "GB"]:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} TB"


def ensure_dir(directory: str) -> Path:
    """
    Ensure directory exists, create if not
    
    Args:
        directory: Directory path
    
    Returns:
        Path object of the directory
    """
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path


def validate_json(data: str) -> tuple[bool, Optional[Dict[str, Any]]]:
    """
    Validate and parse JSON string
    
    Args:
        data: JSON string to validate
    
    Returns:
        Tuple of (is_valid, parsed_data)
    """
    try:
        parsed = json.loads(data)
        return True, parsed
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON: {e}")
        return False, None


def extract_json_from_text(text: str) -> Optional[Dict[str, Any]]:
    """
    Extract JSON object from text containing JSON
    
    Args:
        text: Text that may contain JSON
    
    Returns:
        Extracted JSON or None
    """
    import re
    
    # Try to find JSON object in text
    json_pattern = r"\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}"
    matches = re.findall(json_pattern, text, re.DOTALL)
    
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    return None


def get_file_info(filepath: str) -> Dict[str, Any]:
    """
    Get file information
    
    Args:
        filepath: Path to file
    
    Returns:
        Dictionary with file info
    """
    try:
        path = Path(filepath)
        stat = path.stat()
        
        return {
            "name": path.name,
            "size": stat.st_size,
            "size_readable": format_bytes(stat.st_size),
            "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "extension": path.suffix.lower()
        }
    except Exception as e:
        logger.error(f"Error getting file info for {filepath}: {e}")
        return {}
