"""
Train Risk Prediction Model
Using Logistic Regression for pregnancy risk prediction
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
    roc_curve
)
import pickle
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RiskModelTrainer:
    """Train logistic regression model for pregnancy risk prediction"""
    
    FEATURE_COLUMNS = [
        'age',
        'weeks_pregnant',
        'distance_to_clinic',
        'previous_complication',
        'bleeding',
        'dizziness',
        'fever',
        'pain'
    ]
    
    TARGET_COLUMN = 'high_risk'
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.metrics = {}
    
    def load_data(self, data_path: str) -> pd.DataFrame:
        """Load training data"""
        try:
            df = pd.read_csv(data_path)
            logger.info(f"Loaded {len(df)} records from {data_path}")
            return df
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def prepare_data(self, df: pd.DataFrame) -> tuple:
        """Prepare features and target"""
        try:
            X = df[self.FEATURE_COLUMNS]
            y = df[self.TARGET_COLUMN]
            
            logger.info(f"Features shape: {X.shape}")
            logger.info(f"Target distribution:\n{y.value_counts()}")
            
            return X, y
        except Exception as e:
            logger.error(f"Error preparing data: {str(e)}")
            raise
    
    def train(self, X: pd.DataFrame, y: pd.Series) -> None:
        """Train logistic regression model"""
        try:
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model
            self.model = LogisticRegression(
                random_state=42,
                max_iter=1000,
                class_weight='balanced'  # Handle class imbalance
            )
            self.model.fit(X_train_scaled, y_train)
            
            logger.info("Model training completed")
            
            # Evaluate
            self._evaluate(X_test_scaled, y_test)
            
            return self
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            raise
    
    def _evaluate(self, X_test: np.ndarray, y_test: pd.Series) -> None:
        """Evaluate model performance"""
        try:
            y_pred = self.model.predict(X_test)
            y_pred_proba = self.model.predict_proba(X_test)[:, 1]
            
            # Metrics
            self.metrics['accuracy'] = self.model.score(X_test, y_test)
            self.metrics['roc_auc'] = roc_auc_score(y_test, y_pred_proba)
            self.metrics['confusion_matrix'] = confusion_matrix(y_test, y_pred).tolist()
            
            logger.info(f"\nModel Evaluation:")
            logger.info(f"Accuracy: {self.metrics['accuracy']:.4f}")
            logger.info(f"ROC-AUC: {self.metrics['roc_auc']:.4f}")
            logger.info(f"\nClassification Report:\n{classification_report(y_test, y_pred)}")
            
        except Exception as e:
            logger.error(f"Error evaluating model: {str(e)}")
            raise
    
    def save_model(self, model_path: str) -> None:
        """Save model to pickle file"""
        try:
            with open(model_path, 'wb') as f:
                pickle.dump(self.model, f)
            logger.info(f"Model saved to {model_path}")
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            raise
    
    def save_scaler(self, scaler_path: str) -> None:
        """Save scaler to pickle file"""
        try:
            with open(scaler_path, 'wb') as f:
                pickle.dump(self.scaler, f)
            logger.info(f"Scaler saved to {scaler_path}")
        except Exception as e:
            logger.error(f"Error saving scaler: {str(e)}")
            raise
    
    def get_feature_importance(self) -> dict:
        """Get feature importance from model coefficients"""
        if self.model is None:
            return {}
        
        importance = {}
        for feature, coef in zip(self.FEATURE_COLUMNS, self.model.coef_[0]):
            importance[feature] = float(coef)
        
        return dict(sorted(importance.items(), key=lambda x: abs(x[1]), reverse=True))

def main():
    """Main training script"""
    logger.info("Starting model training...")
    
    # Initialize trainer
    trainer = RiskModelTrainer()
    
    # Load data
    df = trainer.load_data('data/synthetic_dataset.csv')
    
    # Prepare data
    X, y = trainer.prepare_data(df)
    
    # Train model
    trainer.train(X, y)
    
    # Save model
    trainer.save_model('ai/risk_model.pkl')
    trainer.save_scaler('ai/scaler.pkl')
    
    # Display feature importance
    logger.info("\nFeature Importance:")
    for feature, importance in trainer.get_feature_importance().items():
        logger.info(f"  {feature}: {importance:.4f}")
    
    logger.info("\nTraining completed!")

if __name__ == "__main__":
    main()
