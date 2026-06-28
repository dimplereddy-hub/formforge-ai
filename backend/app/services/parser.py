"""Parser service for validating and cleaning AI output"""
import logging
import json
import re
from typing import Dict, Any, Optional, Tuple, Union


logger = logging.getLogger(__name__)


class ParserService:
    """Service for parsing and validating JSON responses from AI"""
    
    @staticmethod
    def validate_json(data: Union[str, Dict, Any]) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate if data is valid JSON or can be converted to it
        
        Args:
            data: Data to validate (string, dict, or any)
        
        Returns:
            Tuple of (is_valid, parsed_data)
        """
        # If already a dict, it's valid
        if isinstance(data, dict):
            return True, data
        
        # If it's a string, try to parse
        if isinstance(data, str):
            try:
                parsed = json.loads(data)
                return True, parsed if isinstance(parsed, dict) else {}
            except json.JSONDecodeError:
                logger.debug(f"Failed to parse JSON string: {data[:100]}")
                return False, None
        
        # Try to convert to dict
        try:
            if hasattr(data, '__dict__'):
                return True, data.__dict__
        except Exception:
            pass
        
        return False, None
    
    @staticmethod
    def fix_common_json_errors(text: str) -> str:
        """
        Attempt to fix common JSON formatting errors
        
        Args:
            text: Potentially malformed JSON string
        
        Returns:
            Cleaned JSON string
        """
        # Remove markdown code blocks
        text = re.sub(r'^```json\s*', '', text)
        text = re.sub(r'```\s*$', '', text)
        text = re.sub(r'^```\s*', '', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        # Find the first { and last }
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        
        if start_idx >= 0 and end_idx > start_idx:
            text = text[start_idx:end_idx + 1]
        
        # Fix trailing commas
        text = re.sub(r',(\s*[}\]])', r'\1', text)
        
        # Fix single quotes to double quotes (carefully)
        # This is a simple approach - more robust parsing might be needed for complex cases
        text = re.sub(r":\s*'([^']*)'", r': "\1"', text)
        
        # Fix unquoted true/false/null
        text = re.sub(r':\s*true\b', ': true', text)
        text = re.sub(r':\s*false\b', ': false', text)
        text = re.sub(r':\s*null\b', ': null', text)
        
        return text
    
    @staticmethod
    def extract_fields(data: Dict[str, Any], required_fields: Optional[list] = None) -> Dict[str, Any]:
        """
        Extract and validate required fields from parsed JSON
        
        Args:
            data: Parsed JSON data
            required_fields: List of field names that must be present
        
        Returns:
            Dictionary with extracted fields
        """
        if not isinstance(data, dict):
            logger.warning(f"Data is not a dictionary: {type(data)}")
            return {}
        
        result = {}
        
        if required_fields:
            for field in required_fields:
                if field in data:
                    result[field] = data[field]
                else:
                    logger.warning(f"Required field missing: {field}")
                    result[field] = None
        else:
            result = data.copy()
        
        return result
    
    @staticmethod
    def sanitize_values(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize and clean values in dictionary
        
        Args:
            data: Dictionary to sanitize
        
        Returns:
            Sanitized dictionary
        """
        if not isinstance(data, dict):
            return data
        
        sanitized = {}
        
        for key, value in data.items():
            # Clean key
            clean_key = str(key).strip().lower().replace(" ", "_")
            
            # Clean value
            if isinstance(value, str):
                clean_value = value.strip()
            elif isinstance(value, dict):
                clean_value = ParserService.sanitize_values(value)
            elif isinstance(value, list):
                clean_value = [ParserService.sanitize_values(item) if isinstance(item, dict) else item for item in value]
            else:
                clean_value = value
            
            sanitized[clean_key] = clean_value
        
        return sanitized
    
    @staticmethod
    def merge_json_objects(objects: list) -> Dict[str, Any]:
        """
        Merge multiple JSON objects into one
        
        Args:
            objects: List of dictionaries to merge
        
        Returns:
            Merged dictionary
        """
        result = {}
        
        for obj in objects:
            if isinstance(obj, dict):
                result.update(obj)
        
        return result
    
    @staticmethod
    def flatten_json(data: Dict[str, Any], parent_key: str = '', sep: str = '.') -> Dict[str, Any]:
        """
        Flatten nested JSON structure
        
        Args:
            data: Dictionary to flatten
            parent_key: Parent key for nested items
            sep: Separator for nested keys
        
        Returns:
            Flattened dictionary
        """
        items = []
        
        for key, value in data.items():
            new_key = f"{parent_key}{sep}{key}" if parent_key else key
            
            if isinstance(value, dict):
                items.extend(ParserService.flatten_json(value, new_key, sep).items())
            elif isinstance(value, list):
                items.append((new_key, json.dumps(value)))
            else:
                items.append((new_key, value))
        
        return dict(items)
    
    @staticmethod
    def validate_against_schema(data: Dict[str, Any], schema: Dict[str, Any]) -> Tuple[bool, list]:
        """
        Validate data against a schema
        
        Args:
            data: Data to validate
            schema: Schema to validate against
        
        Returns:
            Tuple of (is_valid, list of errors)
        """
        errors = []
        
        for field, field_schema in schema.items():
            if field not in data:
                if field_schema.get("required", False):
                    errors.append(f"Missing required field: {field}")
            else:
                value = data[field]
                expected_type = field_schema.get("type", None)
                
                if expected_type:
                    if not isinstance(value, expected_type):
                        errors.append(f"Field {field} has wrong type: expected {expected_type.__name__}, got {type(value).__name__}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def convert_types(data: Dict[str, Any], type_hints: Dict[str, type]) -> Dict[str, Any]:
        """
        Convert dictionary values to specified types
        
        Args:
            data: Dictionary to convert
            type_hints: Dictionary mapping field names to target types
        
        Returns:
            Dictionary with converted types
        """
        converted = {}
        
        for key, value in data.items():
            if key in type_hints and value is not None:
                target_type = type_hints[key]
                try:
                    converted[key] = target_type(value)
                except (ValueError, TypeError) as e:
                    logger.warning(f"Failed to convert {key} to {target_type.__name__}: {e}")
                    converted[key] = value
            else:
                converted[key] = value
        
        return converted


# Initialize parser service
parser_service = ParserService()
