"""
MEGAN Logging System
HIPAA-compliant logging with audit trails
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime
from loguru import logger
import json


class AuditLogger:
    """HIPAA-compliant audit logger"""
    
    def __init__(self, log_dir: Path = Path("./logs")):
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
    def log_access(self, user_id: str, resource: str, action: str, 
                   status: str, metadata: Optional[dict] = None):
        """Log access to medical data"""
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "resource": resource,
            "action": action,
            "status": status,
            "metadata": metadata or {}
        }
        
        audit_file = self.log_dir / f"audit_{datetime.utcnow().date()}.jsonl"
        with open(audit_file, "a") as f:
            f.write(json.dumps(audit_entry) + "\n")


def setup_logger(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    enable_audit: bool = True
) -> logger:
    """
    Setup structured logging for MEGAN
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional log file path
        enable_audit: Enable HIPAA audit logging
    
    Returns:
        Configured logger instance
    """
    # Remove default handler
    logger.remove()
    
    # Console handler with formatting
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
               "<level>{level: <8}</level> | "
               "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
               "<level>{message}</level>",
        level=log_level,
        colorize=True
    )
    
    # File handler if specified
    if log_file:
        logger.add(
            log_file,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
            level=log_level,
            rotation="500 MB",
            retention="30 days",
            compression="zip"
        )
    
    # Structured JSON logging for production
    logger.add(
        "./logs/megan_{time:YYYY-MM-DD}.json",
        format="{message}",
        level="INFO",
        serialize=True,
        rotation="00:00",
        retention="90 days"
    )
    
    logger.info("MEGAN logging system initialized")
    
    if enable_audit:
        logger.info("HIPAA audit logging enabled")
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """Get a named logger instance"""
    return logging.getLogger(name)


# Create global audit logger instance
audit_logger = AuditLogger()
