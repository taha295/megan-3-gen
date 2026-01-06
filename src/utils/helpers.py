"""
Utility functions
"""

from typing import Any, Dict
import json
from pathlib import Path
from loguru import logger


def save_json(data: Dict[str, Any], filepath: Path):
    """Save dictionary to JSON file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved JSON to {filepath}")
    except Exception as e:
        logger.error(f"Failed to save JSON: {e}")
        raise


def load_json(filepath: Path) -> Dict[str, Any]:
    """Load JSON file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        logger.error(f"Failed to load JSON: {e}")
        raise


def format_medical_text(text: str, max_length: int = 500) -> str:
    """Format medical text for display"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def validate_patient_id(patient_id: str) -> bool:
    """Validate patient ID format"""
    # Should be anonymized format: ANON_XXXXXXXXXXXX
    return patient_id.startswith("ANON_") and len(patient_id) == 17
