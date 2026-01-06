"""
Evaluation metrics for medical models
"""

from typing import Dict, List, Any
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
    roc_auc_score
)
from loguru import logger


class MedicalEvaluator:
    """
    Evaluate medical model performance
    """
    
    def __init__(self):
        self.results = {}
        
    def calculate_metrics(self,
                         y_true: List[int],
                         y_pred: List[int],
                         y_prob: List[float] = None) -> Dict[str, float]:
        """
        Calculate comprehensive medical metrics
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_prob: Prediction probabilities
            
        Returns:
            Dictionary of metrics
        """
        # Basic metrics
        accuracy = accuracy_score(y_true, y_pred)
        precision, recall, f1, support = precision_recall_fscore_support(
            y_true, y_pred, average='weighted'
        )
        
        metrics = {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "sensitivity": recall,  # Same as recall
            "specificity": self._calculate_specificity(y_true, y_pred)
        }
        
        # AUC if probabilities provided
        if y_prob is not None:
            try:
                metrics["auc_roc"] = roc_auc_score(y_true, y_prob)
            except:
                pass
        
        logger.info(f"Evaluation metrics: {metrics}")
        return metrics
    
    def _calculate_specificity(self, y_true, y_pred) -> float:
        """Calculate specificity (true negative rate)"""
        cm = confusion_matrix(y_true, y_pred)
        if cm.shape == (2, 2):
            tn, fp, fn, tp = cm.ravel()
            specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
            return specificity
        return 0.0
    
    def clinical_validation(self,
                          predictions: List[Dict],
                          ground_truth: List[Dict]) -> Dict[str, Any]:
        """
        Clinical validation scores
        
        Args:
            predictions: Model predictions
            ground_truth: Clinical ground truth
            
        Returns:
            Validation results
        """
        validation = {
            "clinical_accuracy": 0.0,
            "safety_violations": 0,
            "recommendation_quality": 0.0
        }
        
        # Compare predictions with clinical ground truth
        matches = 0
        for pred, truth in zip(predictions, ground_truth):
            if pred.get("diagnosis") == truth.get("diagnosis"):
                matches += 1
        
        validation["clinical_accuracy"] = matches / len(predictions) if predictions else 0
        
        logger.info(f"Clinical validation: {validation}")
        return validation
