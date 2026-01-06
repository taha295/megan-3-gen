#!/usr/bin/env python3
"""
Train MEGAN Model
Fine-tune medical LLM with LoRA
"""

import sys
from pathlib import Path
import argparse

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import get_config
from src.logger import setup_logger
from src.models.trainer import MedicalModelTrainer
from loguru import logger


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description="Train MEGAN medical model")
    parser.add_argument(
        "--base_model",
        type=str,
        default="meta-llama/Llama-2-7b-hf",
        help="Base model to fine-tune"
    )
    parser.add_argument(
        "--data_path",
        type=str,
        required=True,
        help="Path to training data (JSONL format)"
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="./models/megan_v1",
        help="Output directory for trained model"
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=3,
        help="Number of training epochs"
    )
    parser.add_argument(
        "--use_qlora",
        action="store_true",
        help="Use QLoRA (4-bit quantization)"
    )
    
    return parser.parse_args()


def main():
    """Main training function"""
    args = parse_args()
    
    logger.info("Starting MEGAN model training")
    logger.info(f"Base model: {args.base_model}")
    logger.info(f"Training data: {args.data_path}")
    logger.info(f"Output directory: {args.output_dir}")
    
    # Initialize trainer
    config = get_config()
    trainer = MedicalModelTrainer(config)
    
    # Train model
    try:
        output_path = trainer.train(
            base_model=args.base_model,
            training_data_path=Path(args.data_path),
            output_dir=Path(args.output_dir),
            num_epochs=args.epochs,
            use_qlora=args.use_qlora
        )
        
        logger.info(f"Training complete! Model saved to: {output_path}")
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    setup_logger()
    main()
