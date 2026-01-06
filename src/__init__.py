"""
MEGAN - Medical 3rd Generation Automation
Core initialization module
"""

__version__ = "1.0.0"
__author__ = "MEGAN Development Team"
__license__ = "MIT"

from .config import MEGANConfig
from .logger import setup_logger

__all__ = ["MEGANConfig", "setup_logger", "__version__"]
