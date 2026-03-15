"""
Test and Demonstration Script for Risk Scoring with SHAP Explainability

This script demonstrates:
1. Training the risk model
2. Making predictions
3. Getting SHAP explanations
4. Batch processing
5. API integration
"""

import sys
from pathlib import Path
import json
import numpy as np

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

def test_model_training():
    """Test 1: Train the risk model"""
    print("\n" + "="*70)
    print("TEST 1: TRAINING RISK MODEL")
    print("="*70)
    
    from train_risk_model import RiskModelTrainer
    
    trainer = RiskModelTrainer()
    model_path = trainer.run()
    
    print(f"\n✓ Model trained successfully!")
    print(f"  Model saved to: {model_path}")
    return model_path


def test_risk_prediction():
    """Test 2: Make risk predictions"""
    print("\n" + "="*70)
    print("TEST 2: RISK PREDICTION")
    print("="*70)
    
    from services.risk_service import RiskService
    
    risk_service = RiskService()
    
    # Test case 1: High risk (bleeding + pain)
    print("\n📋 Test Case 1: High Risk (Bleeding + Abdominal Pain)")
    print("-" * 70)
    
    prediction = risk_service.predict_risk(
        bleeding=1,           # Present
        dizziness=0,
        fever=0,
        abdominal_pain=1,     # Present
        headache=0,
        vomiting=0,
        swelling=0,
        fatigue=0
    )
    
    print(f"Risk Score: {prediction['risk_score']:.2%}")
    print(f"Risk Level: {prediction['risk_level']}")
    print(f"Confidence: {prediction['confidence']:.2%}")
    print(f"Alert Required: {prediction['alert_required']}")
    print(f"Priority: {prediction['priority']}")
    
    # Test case 2: Low risk
    print("\n📋 Test Case 2: Low Risk (No Symptoms)")
    print("-" * 70)
    
    prediction = risk_service.predict_risk(
        bleeding=0,
        dizziness=0,
        fever=0,
        abdominal_pain=0,
        headache=0,
        vomiting=0,
        swelling=0,
        fatigue=0
    )
    
    print(f"Risk Score: {prediction['risk_score']:.2%}")
    print(f"Risk Level: {prediction['risk_level']}")
    print(f"Confidence: {prediction['confidence']:.2%}")
    print(f"Alert Required: {prediction['alert_required']}")
    print(f"Priority: {prediction['priority']}")
    
    # Test case 3: Medium risk (multiple symptoms)
    print("\n📋 Test Case 3: Medium Risk (Fever + Vomiting + Dizziness)")
    print("-" * 70)
    
    prediction = risk_service.predict_risk(
        bleeding=0,
        dizziness=1,          # Present
        fever=1,              # Present
        abdominal_pain=0,
        headache=0,
        vomiting=1,           # Present
        swelling=0,
        fatigue=0
    )
    
    print(f"Risk Score: {prediction['risk_score']:.2%}")
    print(f"Risk Level: {prediction['risk_level']}")
    print(f"Confidence: {prediction['confidence']:.2%}")
    print(f"Alert Required: {prediction['alert_required']}")
    print(f"Priority: {prediction['priority']}")


def test_shap_explanation():
    """Test 3: Get SHAP explanations"""
    print("\n" + "="*70)
    print("TEST 3: SHAP EXPLAINABILITY")
    print("="*70)
    
    from services.risk_service import RiskService
    
    risk_service = RiskService()
    
    print("\n📋 Explaining High-Risk Case")
    print("-" * 70)
    
    explanation = risk_service.explain_risk(
        bleeding=1,
        dizziness=0,
        fever=0,
        abdominal_pain=1,
        headache=0,
        vomiting=0,
        swelling=0,
        fatigue=0
    )
    
    # Print prediction
    pred = explanation['prediction']
    print(f"\nPrediction:")
    print(f"  Risk Score: {pred['risk_score']:.2%}")
    print(f"  Risk Level: {pred['risk_level']}")
    print(f"  Confidence: {pred['confidence']:.2%}")
    
    # Print explanation
    exp = explanation['explanation']
    print(f"\nExplanation:")
    print(f"  Summary: {exp['summary']}")
    
    print(f"\nTop Risk Factors (SHAP Values):")
    for i, factor in enumerate(exp['top_factors'], 1):
        shap_val = factor['shap_value']
        direction = "→ increases" if shap_val > 0 else "← decreases"
        print(f"  {i}. {factor['factor']}: {shap_val:.3f} {direction} risk")
    
    print(f"\nClinical Reasoning:")
    for reason in exp['reasoning']:
        print(f"  {reason}")
    
    # Print recommendations
    print(f"\n🏥 Health Recommendations:")
    for rec in explanation['recommendations']:
        print(f"  {rec}")
    
    print(f"\n🚨 Alert Required: {explanation['alert_required']}")
    print(f"   Priority: {explanation['priority']}")


def test_batch_processing():
    """Test 4: Batch risk prediction"""
    print("\n" + "="*70)
    print("TEST 4: BATCH PROCESSING")
    print("="*70)
    
    from services.risk_service import RiskService
    
    risk_service = RiskService()
    
    # Prepare test data
    test_samples = [
        {
            'bleeding': 1,
            'dizziness': 0,
            'fever': 0,
            'abdominal_pain': 1,
            'headache': 0,
            'vomiting': 0,
            'swelling': 0,
            'fatigue': 0
        },
        {
            'bleeding': 0,
            'dizziness': 0,
            'fever': 0,
            'abdominal_pain': 0,
            'headache': 0,
            'vomiting': 0,
            'swelling': 0,
            'fatigue': 0
        },
        {
            'bleeding': 0,
            'dizziness': 1,
            'fever': 1,
            'abdominal_pain': 0,
            'headache': 1,
            'vomiting': 1,
            'swelling': 0,
            'fatigue': 1
        }
    ]
    
    print(f"\nProcessing {len(test_samples)} samples...")
    results = risk_service.batch_predict(test_samples)
    
    # Summary statistics
    high_risk = sum(1 for r in results if r['risk_level'] in ['HIGH', 'CRITICAL'])
    medium_risk = sum(1 for r in results if r['risk_level'] == 'MEDIUM')
    low_risk = sum(1 for r in results if r['risk_level'] == 'LOW')
    
    print(f"\nBatch Results Summary:")
    print(f"  Total samples: {len(results)}")
    print(f"  High/Critical risk: {high_risk}")
    print(f"  Medium risk: {medium_risk}")
    print(f"  Low risk: {low_risk}")
    
    print(f"\nDetailed Results:")
    for i, result in enumerate(results, 1):
        print(f"\n  Sample {i}:")
        print(f"    Risk Level: {result['risk_level']}")
        print(f"    Risk Score: {result['risk_score']:.2%}")
        print(f"    Priority: {result['priority']}")
        print(f"    Alert Required: {result['alert_required']}")


def test_api_integration():
    """Test 5: API integration (requires running server)"""
    print("\n" + "="*70)
    print("TEST 5: API INTEGRATION")
    print("="*70)
    
    try:
        import requests
        
        api_url = "http://localhost:8000"
        
        # Check if API is running
        try:
            response = requests.get(f"{api_url}/health", timeout=2)
            if response.status_code != 200:
                print("⚠️  API not responding correctly")
                return
        except requests.ConnectionError:
            print("⚠️  API not running. Start the server with: python main.py")
            return
        
        print("\n✓ API is running!")
        
        # Test explainability endpoint
        print("\n📋 Testing /api/explainability/explain endpoint")
        print("-" * 70)
        
        payload = {
            "bleeding": 1,
            "dizziness": 0,
            "fever": 0,
            "abdominal_pain": 1,
            "headache": 0,
            "vomiting": 0,
            "swelling": 0,
            "fatigue": 0
        }
        
        response = requests.post(
            f"{api_url}/api/explainability/explain",
            json=payload
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✓ API call successful!")
            print(f"\nResponse:")
            print(json.dumps(result, indent=2))
        else:
            print(f"\n❌ API returned error: {response.status_code}")
            print(f"   {response.text}")
        
        # Test model info
        print("\n📋 Testing /api/explainability/model_info endpoint")
        print("-" * 70)
        
        response = requests.get(f"{api_url}/api/explainability/model_info")
        
        if response.status_code == 200:
            info = response.json()
            print(f"\n✓ Model information retrieved!")
            print(f"  Status: {info.get('status')}")
            print(f"  Model Type: {info.get('model_type')}")
            print(f"  Explainability: {info.get('explainability')}")
            print(f"  Feature Count: {info.get('feature_count')}")
        else:
            print(f"\n❌ API returned error: {response.status_code}")
            
    except ImportError:
        print("⚠️  requests library not installed. Skip API tests.")


def test_feature_descriptions():
    """Test 6: Feature descriptions"""
    print("\n" + "="*70)
    print("TEST 6: FEATURE DESCRIPTIONS")
    print("="*70)
    
    from ai.explain.shap_explainer import FEATURE_INTERPRETATIONS
    
    print(f"\nSymptom Features and Risk Interpretations:")
    print("-" * 70)
    
    for feature, info in FEATURE_INTERPRETATIONS.items():
        severity_color = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🟢'
        }
        
        severity = info['severity']
        color = severity_color.get(severity, '⚪')
        
        print(f"\n{color} {feature.upper()}")
        print(f"   Description: {info['description']}")
        print(f"   Severity: {severity}")
        print(f"   Risk Factor: {info['risk_factor']}")
        print(f"   Threshold: {info['threshold']}")


def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("MOMCARE RISK SCORING WITH SHAP EXPLAINABILITY - TEST SUITE")
    print("="*70)
    
    try:
        # Test 1: Train model
        test_model_training()
        
        # Test 2: Risk prediction
        test_risk_prediction()
        
        # Test 3: SHAP explanation
        test_shap_explanation()
        
        # Test 4: Batch processing
        test_batch_processing()
        
        # Test 5: Feature descriptions
        test_feature_descriptions()
        
        # Test 6: API integration (optional)
        test_api_integration()
        
        # Summary
        print("\n" + "="*70)
        print("✓ ALL TESTS COMPLETED SUCCESSFULLY")
        print("="*70)
        
        print("\n📊 Next Steps:")
        print("  1. Review model training plots in backend/model/plots/")
        print("  2. Start API server: python backend/main.py")
        print("  3. Test API endpoints at: http://localhost:8000/docs")
        print("  4. Check explanations in Django admin or via API")
        print("\n")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
