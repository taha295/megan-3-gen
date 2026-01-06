#!/usr/bin/env python3
"""
Initialize MEGAN Database
Creates necessary tables and initial data
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import get_config
from src.logger import setup_logger
from loguru import logger


def initialize_database():
    """Initialize database schema and seed data"""
    logger.info("Initializing MEGAN database...")
    
    config = get_config()
    
    # Create necessary directories
    config.create_directories()
    logger.info("Created necessary directories")
    
    # Initialize vector store
    logger.info("Initializing vector store...")
    from src.rag.vector_store import MedicalVectorStore
    
    vector_store = MedicalVectorStore(config)
    vector_store.initialize_embedding_model()
    
    # Add sample medical guidelines
    sample_guidelines = [
        {
            "title": "Diabetes Management Guidelines",
            "content": "Standard guidelines for Type 2 Diabetes management including HbA1c targets, medication protocols, and lifestyle interventions.",
            "source": "ADA",
            "year": "2024",
            "organization": "American Diabetes Association"
        },
        {
            "title": "Hypertension Treatment Protocol",
            "content": "Guidelines for hypertension management including blood pressure targets, first-line medications, and monitoring requirements.",
            "source": "AHA",
            "year": "2024",
            "organization": "American Heart Association"
        },
        {
            "title": "Sepsis Early Recognition",
            "content": "Early recognition and management of sepsis including SIRS criteria, qSOFA score, and antibiotic initiation protocols.",
            "source": "SCCM",
            "year": "2024",
            "organization": "Society of Critical Care Medicine"
        }
    ]
    
    vector_store.add_medical_guidelines(sample_guidelines)
    
    # Save vector store
    vector_store_path = config.vector_db_path
    vector_store.save(vector_store_path)
    logger.info(f"Vector store saved to {vector_store_path}")
    
    logger.info("Database initialization complete!")


if __name__ == "__main__":
    setup_logger()
    initialize_database()
