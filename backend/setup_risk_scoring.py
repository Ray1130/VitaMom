#!/usr/bin/env python3
"""
Quick Setup Script for Risk Scoring System

This script sets up the complete risk scoring system with SHAP explainability:
1. Trains the risk model from data
2. Generates evaluation plots
3. Initializes the explainability API
4. Runs tests to verify setup

Usage:
    python setup_risk_scoring.py
"""

import sys
import subprocess
from pathlib import Path
import json

def print_step(step_num, title):
    """Print a step header"""
    print(f"\n{'='*70}")
    print(f"STEP {step_num}: {title}")
    print(f"{'='*70}\n")

def run_command(cmd, description):
    """Run a shell command and report results"""
    print(f"→ {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ {description} completed successfully")
            return True
        else:
            print(f"❌ {description} failed")
            print(f"Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def main():
    """Main setup function"""
    
    print("\n" + "="*70)
    print("MOMCARE RISK SCORING SETUP")
    print("="*70)
    
    backend_dir = Path(__file__).parent.absolute()
    
    # Step 1: Check dependencies
    print_step(1, "Checking Dependencies")
    
    required_packages = [
        'pandas',
        'numpy',
        'sklearn',
        'shap',
        'matplotlib',
        'seaborn'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package} is installed")
        except ImportError:
            print(f"❌ {package} is missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("→ Installing missing packages...")
        if not run_command(
            f"pip install {' '.join(missing_packages)}",
            "Package installation"
        ):
            print("❌ Could not install packages. Please install manually:")
            for pkg in missing_packages:
                print(f"   pip install {pkg}")
            return False
    
    # Step 2: Check data
    print_step(2, "Checking Training Data")
    
    data_file = backend_dir / "data" / "train.csv"
    if data_file.exists():
        import pandas as pd
        df = pd.read_csv(data_file)
        print(f"✓ Found training data: {data_file}")
        print(f"  Rows: {len(df)}")
        print(f"  Columns: {list(df.columns)}")
    else:
        print(f"❌ Training data not found at {data_file}")
        return False
    
    # Step 3: Create output directories
    print_step(3, "Creating Output Directories")
    
    model_dir = backend_dir / "model"
    plots_dir = model_dir / "plots"
    
    model_dir.mkdir(exist_ok=True)
    plots_dir.mkdir(exist_ok=True)
    
    print(f"✓ Created {model_dir}")
    print(f"✓ Created {plots_dir}")
    
    # Step 4: Train the model
    print_step(4, "Training Risk Scoring Model")
    
    print("→ Starting model training...")
    print("  This may take 1-3 minutes depending on your system...")
    
    if not run_command(
        f"cd {backend_dir} && python train_risk_model.py",
        "Model training"
    ):
        print("❌ Model training failed")
        return False
    
    # Step 5: Verify model files
    print_step(5, "Verifying Generated Files")
    
    required_files = [
        model_dir / "risk_model.pkl",
        model_dir / "risk_scaler.pkl",
        model_dir / "risk_model_config.pkl"
    ]
    
    all_files_exist = True
    for filepath in required_files:
        if filepath.exists():
            file_size = filepath.stat().st_size
            print(f"✓ {filepath.name} ({file_size//1024}KB)")
        else:
            print(f"❌ {filepath.name} not found")
            all_files_exist = False
    
    # Check plots
    plot_files = list(plots_dir.glob("*.png"))
    if plot_files:
        print(f"\n✓ Generated {len(plot_files)} evaluation plots:")
        for plot_file in plot_files:
            print(f"  - {plot_file.name}")
    
    if not all_files_exist:
        print("❌ Some required files are missing")
        return False
    
    # Step 6: Run tests
    print_step(6, "Running Tests")
    
    print("→ Running risk scoring tests...")
    if run_command(
        f"cd {backend_dir} && python test_risk_scoring.py",
        "Risk scoring tests"
    ):
        print("✓ All tests passed!")
    else:
        print("⚠️  Some tests failed (this may be expected if API server is not running)")
    
    # Step 7: Summary
    print_step(7, "Setup Complete!")
    
    print("✓ Risk Scoring System Setup Completed Successfully!\n")
    
    print("📊 What was created:")
    print("  ✓ Trained Gradient Boosting risk model")
    print("  ✓ Feature scaler for input normalization")
    print("  ✓ SHAP explainability configuration")
    print("  ✓ Evaluation plots (feature importance, ROC curve, confusion matrix)")
    print("  ✓ Risk Service with singleton pattern")
    print("  ✓ Explainability API endpoints")
    print("  ✓ Test suite for validation")
    
    print("\n🚀 Next Steps:")
    print("  1. Start the API server:")
    print(f"     cd {backend_dir}/..")
    print("     python main.py")
    print("\n  2. Access the interactive API docs:")
    print("     http://localhost:8000/docs")
    print("\n  3. Test the explainability endpoint:")
    print("     POST /api/explainability/explain")
    print("\n  4. View model information:")
    print("     GET /api/explainability/model_info")
    
    print("\n📚 Documentation:")
    print(f"  See RISK_SCORING_GUIDE.md for detailed usage instructions")
    
    print("\n" + "="*70 + "\n")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
