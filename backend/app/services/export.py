"""Export service for exporting records to various formats"""
import logging
import json
import csv
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime

from app.utils import ensure_dir


logger = logging.getLogger(__name__)


class ExportService:
    """Service for exporting form records to different formats"""
    
    @staticmethod
    def export_to_json(
        records: List[Dict[str, Any]],
        output_path: Optional[str] = None,
        pretty: bool = True
    ) -> Dict[str, Any]:
        """
        Export records to JSON format
        
        Args:
            records: List of record dictionaries
            output_path: Optional path to save JSON file
            pretty: Whether to pretty-print JSON
        
        Returns:
            Dictionary containing export data and metadata
        """
        export_data = {
            "metadata": {
                "format": "JSON",
                "export_date": datetime.now().isoformat(),
                "record_count": len(records)
            },
            "records": records
        }
        
        if output_path:
            try:
                # Ensure directory exists
                ensure_dir(str(Path(output_path).parent))
                
                with open(output_path, "w", encoding="utf-8") as f:
                    json.dump(
                        export_data,
                        f,
                        indent=2 if pretty else None,
                        ensure_ascii=False
                    )
                
                logger.info(f"Exported {len(records)} records to JSON: {output_path}")
                export_data["file_path"] = output_path
                export_data["status"] = "success"
            except Exception as e:
                logger.error(f"Failed to export to JSON: {e}")
                export_data["status"] = "error"
                export_data["error"] = str(e)
        else:
            export_data["status"] = "success"
        
        return export_data
    
    @staticmethod
    def export_to_csv(
        records: List[Dict[str, Any]],
        output_path: Optional[str] = None,
        flatten: bool = True
    ) -> Dict[str, Any]:
        """
        Export records to CSV format
        
        Args:
            records: List of record dictionaries
            output_path: Optional path to save CSV file
            flatten: Whether to flatten nested JSON
        
        Returns:
            Dictionary containing export data and metadata
        """
        export_data = {
            "metadata": {
                "format": "CSV",
                "export_date": datetime.now().isoformat(),
                "record_count": len(records)
            },
            "status": "success"
        }
        
        if not records:
            export_data["status"] = "success"
            export_data["message"] = "No records to export"
            return export_data
        
        try:
            # Process records for CSV export
            csv_records = []
            
            for record in records:
                csv_record = {}
                
                for key, value in record.items():
                    if flatten and isinstance(value, dict):
                        # Flatten nested dictionaries
                        for nested_key, nested_value in value.items():
                            flat_key = f"{key}_{nested_key}"
                            csv_record[flat_key] = json.dumps(nested_value) if isinstance(nested_value, (dict, list)) else nested_value
                    elif isinstance(value, (dict, list)):
                        csv_record[key] = json.dumps(value)
                    else:
                        csv_record[key] = value
                
                csv_records.append(csv_record)
            
            if output_path:
                # Ensure directory exists
                ensure_dir(str(Path(output_path).parent))
                
                # Get all fieldnames
                fieldnames = set()
                for record in csv_records:
                    fieldnames.update(record.keys())
                fieldnames = sorted(list(fieldnames))
                
                # Write CSV
                with open(output_path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(csv_records)
                
                logger.info(f"Exported {len(records)} records to CSV: {output_path}")
                export_data["file_path"] = output_path
            
            export_data["record_count"] = len(csv_records)
        
        except Exception as e:
            logger.error(f"Failed to export to CSV: {e}")
            export_data["status"] = "error"
            export_data["error"] = str(e)
        
        return export_data
    
    @staticmethod
    def export_to_jsonl(
        records: List[Dict[str, Any]],
        output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Export records to JSONL (JSON Lines) format
        
        Args:
            records: List of record dictionaries
            output_path: Optional path to save JSONL file
        
        Returns:
            Dictionary containing export data and metadata
        """
        export_data = {
            "metadata": {
                "format": "JSONL",
                "export_date": datetime.now().isoformat(),
                "record_count": len(records)
            },
            "status": "success"
        }
        
        if output_path:
            try:
                # Ensure directory exists
                ensure_dir(str(Path(output_path).parent))
                
                with open(output_path, "w", encoding="utf-8") as f:
                    for record in records:
                        f.write(json.dumps(record, ensure_ascii=False) + "\n")
                
                logger.info(f"Exported {len(records)} records to JSONL: {output_path}")
                export_data["file_path"] = output_path
            
            except Exception as e:
                logger.error(f"Failed to export to JSONL: {e}")
                export_data["status"] = "error"
                export_data["error"] = str(e)
        
        return export_data
    
    @staticmethod
    def batch_export(
        records: List[Dict[str, Any]],
        output_dir: str,
        formats: Optional[List[str]] = None,
        filename_prefix: str = "export"
    ) -> Dict[str, Any]:
        """
        Export records to multiple formats at once
        
        Args:
            records: List of record dictionaries
            output_dir: Directory to save exported files
            formats: List of formats to export (json, csv, jsonl)
            filename_prefix: Prefix for output filenames
        
        Returns:
            Dictionary containing export results for all formats
        """
        if formats is None:
            formats = ["json", "csv", "jsonl"]
        
        results = {
            "export_date": datetime.now().isoformat(),
            "record_count": len(records),
            "formats": {}
        }
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for fmt in formats:
            fmt_lower = fmt.lower()
            
            if fmt_lower == "json":
                output_path = str(Path(output_dir) / f"{filename_prefix}_{timestamp}.json")
                results["formats"]["json"] = ExportService.export_to_json(records, output_path)
            
            elif fmt_lower == "csv":
                output_path = str(Path(output_dir) / f"{filename_prefix}_{timestamp}.csv")
                results["formats"]["csv"] = ExportService.export_to_csv(records, output_path)
            
            elif fmt_lower == "jsonl":
                output_path = str(Path(output_dir) / f"{filename_prefix}_{timestamp}.jsonl")
                results["formats"]["jsonl"] = ExportService.export_to_jsonl(records, output_path)
        
        return results


# Initialize export service
export_service = ExportService()
