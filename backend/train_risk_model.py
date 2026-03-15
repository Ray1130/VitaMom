"""
Train Risk Scoring Model using Pregnancy Symptom Data
Generates risk_model.pkl using symptom features and creates SHAP explainability
"""

import pandas as pd
import numpy as np
import pickle
import logging
import os
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
    roc_curve,
    precision_recall_curve,
    f1_score
)
import matplotlib.pyplot as plt
import seaborn as sns

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Define paths
PROJECT_ROOT = Path(__file__).parent.absolute()
DATA_PATH = PROJECT_ROOT / "data" / "train.csv"
MODEL_OUTPUT_DIR = PROJECT_ROOT / "model"
PLOT_OUTPUT_DIR = PROJECT_ROOT / "model" / "plots"

# Risk categories based on symptom severity
SYMPTOM_RISK_MAPPING = {
    'bleeding': 0.9,           # Highest risk
    'dizziness': 0.7,          # High risk
    'fever': 0.6,              # Medium-high
    'abdominal_pain': 0.65,    # Medium-high
    'vomiting': 0.6,           # Medium-high
    'headache': 0.4,           # Medium
    'swelling': 0.5,           # Medium
    'fatigue': 0.3             # Low-medium
}

class RiskModelTrainer:
    """
    Train risk scoring model for maternal health
    Uses symptom data to predict high-risk pregnancies
    """
    
    def __init__(self):
        """Initialize trainer"""
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        self.metrics = {}
        self.X_test = None
        self.y_test = None
        self.y_pred = None
        self.y_pred_proba = None
        
        # Create output directories
        MODEL_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        PLOT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    def load_data(self) -> pd.DataFrame:
        """Load symptom data from CSV"""
        try:
            logger.info(f"Loading data from {DATA_PATH}...")
            df = pd.read_csv(DATA_PATH)
            logger.info(f"Loaded {len(df)} records")
            logger.info(f"Columns: {df.columns.tolist()}")
            return df
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def generate_risk_labels(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate high_risk labels based on symptom severity
        
        Rule: Consider HIGH RISK if:
        - Has bleeding (highest priority)
        - Has 3+ symptoms
        - Has dizziness + fever
        - Has dizziness + vomiting
        """
        try:
            logger.info("Generating risk labels from symptoms...")
            
            # Get symptom columns
            symptom_cols = [col for col in df.columns if col != 'text']
            
            # Create risk score
            df['symptom_count'] = df[symptom_cols].sum(axis=1)
            df['has_bleeding'] = df['bleeding'].astype(int)
            df['has_dizziness'] = df['dizziness'].astype(int)
            df['has_fever'] = df['fever'].astype(int)
            df['has_vomiting'] = df['vomiting'].astype(int)
            
            # Risk calculation
            high_risk = (
                (df['has_bleeding'] == 1) |  # Any bleeding
                (df['symptom_count'] >= 3) |  # 3+ symptoms
                ((df['has_dizziness'] == 1) & (df['has_fever'] == 1)) |  # Dizziness + fever
                ((df['has_dizziness'] == 1) & (df['has_vomiting'] == 1))  # Dizziness + vomiting
            )
            
            df['high_risk'] = high_risk.astype(int)
            
            logger.info(f"Risk distribution:\n{df['high_risk'].value_counts()}")
            logger.info(f"Risk ratio: {df['high_risk'].mean():.2%}")
            
            return df
            
        except Exception as e:
            logger.error(f"Error generating labels: {str(e)}")
            raise
    
    def prepare_features(self, df: pd.DataFrame) -> tuple:
        """Prepare feature matrix and target"""
        try:
            # Get symptom columns (all columns except text and generated ones)
            feature_cols = [col for col in df.columns 
                           if col not in ['text', 'symptom_count', 'has_bleeding', 
                                       'has_dizziness', 'has_fever', 'has_vomiting', 
                                       'high_risk']]
            
            self.feature_names = feature_cols
            
            logger.info(f"Using features: {feature_cols}")
            
            X = df[feature_cols].astype(float)
            y = df['high_risk'].astype(int)
            
            logger.info(f"Features shape: {X.shape}")
            logger.info(f"Target shape: {y.shape}")
            
            return X, y
            
        except Exception as e:
            logger.error(f"Error preparing features: {str(e)}")
            raise
    
    def train(self, X: pd.DataFrame, y: pd.Series) -> None:
        """
        Train ensemble model (Random Forest + Gradient Boosting)
        """
        try:
            logger.info("\n" + "="*60)
            logger.info("TRAINING RISK SCORING MODEL")
            logger.info("="*60)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            logger.info(f"\nTrain set size: {len(X_train)}")
            logger.info(f"Test set size: {len(X_test)}")
            logger.info(f"Train positive ratio: {y_train.mean():.2%}")
            logger.info(f"Test positive ratio: {y_test.mean():.2%}")
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Store for later use
            self.X_test = X_test_scaled
            self.y_test = y_test
            
            # Train Gradient Boosting (better for SHAP explanations)
            logger.info("\nTraining Gradient Boosting model...")
            self.model = GradientBoostingClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=42,
                verbose=1
            )
            self.model.fit(X_train_scaled, y_train)
            
            logger.info("✓ Model training completed")
            
            # Evaluate
            self._evaluate(X_test_scaled, y_test)
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            raise
    
    def _evaluate(self, X_test: np.ndarray, y_test: pd.Series) -> None:
        """Evaluate model performance"""
        try:
            logger.info("\n" + "="*60)
            logger.info("MODEL EVALUATION")
            logger.info("="*60)
            
            # Predictions
            y_pred = self.model.predict(X_test)
            y_pred_proba = self.model.predict_proba(X_test)[:, 1]
            
            self.y_pred = y_pred
            self.y_pred_proba = y_pred_proba
            
            # Metrics
            f1 = f1_score(y_test, y_pred)
            roc_auc = roc_auc_score(y_test, y_pred_proba)
            
            logger.info(f"\nF1 Score: {f1:.4f}")
            logger.info(f"ROC AUC: {roc_auc:.4f}")
            
            logger.info("\nClassification Report:")
            logger.info(classification_report(y_test, y_pred, 
                                            target_names=['Low Risk', 'High Risk']))
            
            self.metrics = {
                'f1_score': float(f1),
                'roc_auc': float(roc_auc),
                'train_size': len(X_test),
                'feature_count': X_test.shape[1]
            }
            
        except Exception as e:
            logger.error(f"Error evaluating model: {str(e)}")
            raise
    
    def save_model(self) -> str:
        """Save trained model and scaler"""
        try:
            model_path = MODEL_OUTPUT_DIR / "risk_model.pkl"
            scaler_path = MODEL_OUTPUT_DIR / "risk_scaler.pkl"
            config_path = MODEL_OUTPUT_DIR / "risk_model_config.pkl"
            
            # Save model
            with open(model_path, 'wb') as f:
                pickle.dump(self.model, f)
            logger.info(f"✓ Model saved to {model_path}")
            
            # Save scaler
            with open(scaler_path, 'wb') as f:
                pickle.dump(self.scaler, f)
            logger.info(f"✓ Scaler saved to {scaler_path}")
            
            # Save config
            config = {
                'feature_names': self.feature_names,
                'symptom_risk_mapping': SYMPTOM_RISK_MAPPING,
                'metrics': self.metrics
            }
            with open(config_path, 'wb') as f:
                pickle.dump(config, f)
            logger.info(f"✓ Config saved to {config_path}")
            
            return str(model_path)
            
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            raise
    
    def plot_feature_importance(self) -> None:
        """Plot feature importance"""
        try:
            if self.model is None:
                logger.warning("Model not trained yet")
                return
            
            # Get feature importance
            importances = self.model.feature_importances_
            
            # Create dataframe
            fi_df = pd.DataFrame({
                'feature': self.feature_names,
                'importance': importances
            }).sort_values('importance', ascending=False)
            
            # Plot
            plt.figure(figsize=(10, 6))
            sns.barplot(data=fi_df, x='importance', y='feature', palette='viridis')
            plt.title('Feature Importance in Risk Scoring Model', fontsize=14, fontweight='bold')
            plt.xlabel('Importance Score')
            plt.tight_layout()
            
            plot_path = PLOT_OUTPUT_DIR / "feature_importance.png"
            plt.savefig(plot_path, dpi=300, bbox_inches='tight')
            logger.info(f"✓ Feature importance plot saved to {plot_path}")
            plt.close()
            
        except Exception as e:
            logger.error(f"Error plotting feature importance: {str(e)}")
    
    def plot_confusion_matrix(self) -> None:
        """Plot confusion matrix"""
        try:
            if self.y_pred is None:
                logger.warning("Model not evaluated yet")
                return
            
            cm = confusion_matrix(self.y_test, self.y_pred)
            
            plt.figure(figsize=(8, 6))
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                       xticklabels=['Low Risk', 'High Risk'],
                       yticklabels=['Low Risk', 'High Risk'])
            plt.title('Confusion Matrix - Risk Scoring Model', fontsize=14, fontweight='bold')
            plt.ylabel('Actual')
            plt.xlabel('Predicted')
            plt.tight_layout()
            
            plot_path = PLOT_OUTPUT_DIR / "confusion_matrix.png"
            plt.savefig(plot_path, dpi=300, bbox_inches='tight')
            logger.info(f"✓ Confusion matrix plot saved to {plot_path}")
            plt.close()
            
        except Exception as e:
            logger.error(f"Error plotting confusion matrix: {str(e)}")
    
    def plot_roc_curve(self) -> None:
        """Plot ROC curve"""
        try:
            if self.y_pred_proba is None:
                logger.warning("Model not evaluated yet")
                return
            
            fpr, tpr, _ = roc_curve(self.y_test, self.y_pred_proba)
            auc = roc_auc_score(self.y_test, self.y_pred_proba)
            
            plt.figure(figsize=(8, 6))
            plt.plot(fpr, tpr, label=f'ROC Curve (AUC = {auc:.3f})', linewidth=2)
            plt.plot([0, 1], [0, 1], 'k--', label='Random Classifier', linewidth=1)
            plt.xlabel('False Positive Rate')
            plt.ylabel('True Positive Rate')
            plt.title('ROC Curve - Risk Scoring Model', fontsize=14, fontweight='bold')
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            plot_path = PLOT_OUTPUT_DIR / "roc_curve.png"
            plt.savefig(plot_path, dpi=300, bbox_inches='tight')
            logger.info(f"✓ ROC curve plot saved to {plot_path}")
            plt.close()
            
        except Exception as e:
            logger.error(f"Error plotting ROC curve: {str(e)}")
    
    def run(self) -> str:
        """Execute full training pipeline"""
        try:
            # Load data
            df = self.load_data()
            
            # Generate labels
            df = self.generate_risk_labels(df)
            
            # Prepare features
            X, y = self.prepare_features(df)
            
            # Train model
            self.train(X, y)
            
            # Save model
            model_path = self.save_model()
            
            # Generate plots
            logger.info("\nGenerating evaluation plots...")
            self.plot_feature_importance()
            self.plot_confusion_matrix()
            self.plot_roc_curve()
            
            logger.info("\n" + "="*60)
            logger.info("✓ TRAINING PIPELINE COMPLETED SUCCESSFULLY")
            logger.info("="*60)
            logger.info(f"\nModel saved to: {model_path}")
            logger.info(f"Metrics: {self.metrics}")
            
            return model_path
            
        except Exception as e:
            logger.error(f"Training pipeline failed: {str(e)}")
            raise


if __name__ == "__main__":
    trainer = RiskModelTrainer()
    trainer.run()
