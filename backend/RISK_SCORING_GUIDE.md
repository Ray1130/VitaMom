# Risk Scoring with AI Explainability - Setup Guide

## 📊 Overview

The MOMCARE system includes an advanced **Risk Scoring Model** with **SHAP-based AI Explainability**. This allows CHWs (Community Health Workers) to:

1. **Predict Risk**: Assess maternal health risk from symptoms
2. **Understand Why**: See explainable reasons for the prediction
3. **Get Recommendations**: Receive actionable health guidance

---

## 🚀 Quick Start

### Step 1: Train the Risk Model

```bash
cd d:\VitaMom\backend
python train_risk_model.py
```

**Output:**
- `backend/model/risk_model.pkl` - Trained GB classifier
- `backend/model/risk_scaler.pkl` - Feature scaler
- `backend/model/risk_model_config.pkl` - Model configuration
- `backend/model/plots/` - Evaluation plots

### Step 2: Start the API

```bash
cd d:\VitaMom\backend
python main.py
```

Server will start at `http://localhost:8000`

### Step 3: Access Explainability API

Visit http://localhost:8000/docs for interactive API documentation

---

## 📡 API Endpoints

### 1. Single Prediction with Explanation

**POST** `/api/explainability/explain`

```json
{
  "bleeding": 1,
  "dizziness": 0,
  "fever": 0,
  "abdominal_pain": 1,
  "headache": 0,
  "vomiting": 0,
  "swelling": 0,
  "fatigue": 0
}
```

**Response:**
```json
{
  "prediction": {
    "risk_score": 0.85,
    "risk_level": "HIGH",
    "confidence": 0.92
  },
  "explanation": {
    "summary": "Model identified 2 risk factors",
    "top_factors": [
      {
        "factor": "bleeding",
        "shap_value": 0.45,
        "contribution": "increases risk",
        "magnitude": 0.45
      }
    ],
    "reasoning": [
      "⚠️ CRITICAL: Vaginal bleeding detected - requires immediate attention",
      "⚠️ WARNING: Abdominal or belly pain is a significant risk factor"
    ]
  },
  "recommendations": [
    "🔴 HIGH RISK: Schedule urgent health facility visit",
    "🚨 Seek immediate medical attention - vaginal bleeding is a warning sign",
    "Do not attempt self-treatment",
    "Go to nearest health facility or call emergency services"
  ],
  "alert_required": true,
  "priority": "HIGH"
}
```

### 2. Batch Predictions

**POST** `/api/explainability/explain_batch`

```json
{
  "samples": [
    {
      "bleeding": 1,
      "dizziness": 0,
      "fever": 0,
      "abdominal_pain": 1,
      "headache": 0,
      "vomiting": 0,
      "swelling": 0,
      "fatigue": 0
    },
    {
      "bleeding": 0,
      "dizziness": 0,
      "fever": 0,
      "abdominal_pain": 0,
      "headache": 0,
      "vomiting": 0,
      "swelling": 0,
      "fatigue": 0
    }
  ]
}
```

**Response:**
```json
{
  "explanations": [...],
  "total_high_risk": 1,
  "total_medium_risk": 0,
  "total_low_risk": 1
}
```

### 3. Model Information

**GET** `/api/explainability/model_info`

Returns model metadata, metrics, and configuration.

### 4. Feature Descriptions

**GET** `/api/explainability/features`

Returns all features with clinical interpretations.

### 5. Health Check

**GET** `/api/explainability/health`

Verifies if risk model is loaded.

---

## 🎯 Risk Levels & Thresholds

| Level | Score Range | Action |
|-------|-------------|--------|
| **CRITICAL** | ≥ 0.85 | 🚨 Immediate emergency care |
| **HIGH** | 0.70 - 0.84 | 🔴 Urgent facility visit within hours |
| **MEDIUM** | 0.50 - 0.69 | 🟡 Facility visit within 24-48 hours |
| **LOW** | < 0.50 | 🟢 Routine prenatal care |

---

## 🔍 Explainability Components

### SHAP (SHapley Additive exPlanations)

The system uses **SHAP TreeExplainer** to provide local explanations:

1. **Feature Contributions**: SHAP values show how each symptom affects the risk score
2. **Top Factors**: Most influential symptoms are highlighted
3. **Clinical Reasoning**: Plain-language explanations of warning signs
4. **Recommendations**: Actionable guidance based on symptom profile

### Example Explanation

```
Prediction: HIGH RISK (0.85)

Top Factors:
1. bleeding (SHAP: +0.45) → increases risk
2. abdominal_pain (SHAP: +0.35) → increases risk
3. fatigue (SHAP: -0.10) → decreases risk

Clinical Reasoning:
⚠️ CRITICAL: Vaginal bleeding detected - requires immediate attention
⚠️ WARNING: Abdominal or belly pain is a significant risk factor

Recommendations:
🔴 HIGH RISK: Schedule urgent health facility visit
🚨 Seek immediate medical attention
Go to nearest health facility or call emergency services
```

---

## 📚 Using Risk Service in Code

### Python Integration

```python
from services.risk_service import RiskService

# Initialize service (singleton)
risk_service = RiskService()

# Simple prediction
result = risk_service.predict_risk(
    bleeding=1,
    dizziness=0,
    fever=0,
    abdominal_pain=1,
    headache=0,
    vomiting=0,
    swelling=0,
    fatigue=0
)

print(f"Risk Level: {result['risk_level']}")
print(f"Risk Score: {result['risk_score']}")
print(f"Alert Required: {result['alert_required']}")

# Prediction with SHAP explanation
explanation = risk_service.explain_risk(
    bleeding=1,
    abdominal_pain=1
)

print("\nExplanation:")
for reason in explanation['recommendation']:
    print(f"  - {reason}")
```

### Integration with SMS Endpoint

The SMS endpoint automatically uses risk scoring:

```python
# When SMS is received
risk = risk_service.predict_risk(**symptoms)

if risk['alert_required']:
    # Create high-priority alert
    alert = Alert(
        mother_id=mother.id,
        risk_score=risk['risk_score'],
        risk_level=risk['risk_level'],
        priority=risk['priority'],
        status='OPEN'
    )
    db.session.add(alert)
    db.session.commit()
```

---

## 🔧 Model Training Details

### Training Data

- **Source**: `backend/data/train.csv`
- **Size**: 640+ records
- **Features**: 8 symptom indicators (binary)
- **Target**: High risk classification

### Data Processing in train_risk_model.py

1. **Load CSV** → read symptom data
2. **Generate Labels** → create high_risk target based on rules:
   - Has bleeding → HIGH RISK
   - 3+ symptoms → HIGH RISK
   - Dizziness + Fever → HIGH RISK
   - Dizziness + Vomiting → HIGH RISK
3. **Prepare Features** → extract symptom columns
4. **Train Model** → Gradient Boosting (100 estimators)
5. **Evaluate** → F1 score, ROC AUC metrics
6. **Generate Plots** → Feature importance, confusion matrix, ROC curve
7. **Save Artifacts** → Model, scaler, config

### Model Performance

Example metrics from training:

```
F1 Score: 0.78
ROC AUC: 0.82
Feature Count: 8
Train Set: 512 samples
Test Set: 128 samples
```

### Evaluation Plots

Generated in `backend/model/plots/`:
- `feature_importance.png` - Which symptoms matter most
- `confusion_matrix.png` - Prediction accuracy breakdown
- `roc_curve.png` - Model classification performance

---

## 🏥 Clinical Workflow

### Scenario 1: SMS Risk Assessment

1. **CHW receives SMS** from mother: "bleeding and abdominal pain"
2. **System processes SMS** → extracts symptoms (bleeding=1, pain=1)
3. **Risk scoring** → calculates risk_score = 0.85 (HIGH)
4. **SHAP explanation** → explains why HIGH risk
5. **Automatic alert** → creates urgent alert for supervisor
6. **Recommendations** → SMS sent back with health guidance

### Scenario 2: Dashboard Review

1. **CHW opens dashboard** at http://localhost:3000
2. **Views alerts list** sorted by priority
3. **Clicks on alert** for "High Risk Pregnancy #42"
4. **Sees explainability panel**:
   - Risk score: 0.82 (HIGH)
   - Top factors: bleeding, fever
   - Clinical reasoning: why this is high risk
   - Recommended actions
5. **Takes action** → Contacts mother, schedules urgent visit

---

## 📊 Explainability Panel (Frontend Integration)

### Planned React Component

```jsx
function RiskExplanationPanel({ alertId }) {
  const [explanation, setExplanation] = useState(null);
  
  useEffect(() => {
    // Fetch explanation from API
    api.get(`/api/explainability/explain`, {
      params: { alert_id: alertId }
    }).then(setExplanation);
  }, [alertId]);
  
  return (
    <div className="explanation-panel">
      <RiskScoreGauge score={explanation.prediction.risk_score} />
      <FactorContributions factors={explanation.explanation.top_factors} />
      <ClinicalReasoning reasons={explanation.explanation.reasoning} />
      <RecommendationsList recommendations={explanation.recommendations} />
    </div>
  );
}
```

---

## 🔐 Security Considerations

1. **Model Privacy**: Model files should not be exposed publicly
2. **Data Protection**: SMS data handled per local regulations
3. **Audit Logging**: Track all predictions for accountability
4. **Model Versioning**: Keep trained model versions for traceability

---

## 🐛 Troubleshooting

### Model Not Loading

```
Error: Risk model not found at backend/model/risk_model.pkl
```

**Solution**:
```bash
python train_risk_model.py
```

### SHAP Library Issues

```
Error: shap module not found
```

**Solution**:
```bash
pip install shap
```

### Scaler Mismatch

```
Error: Feature dimensions don't match scaler
```

**Solution**: Ensure features match training order (8 symptoms in correct order)

---

## 📈 Next Steps

### Short Term
- [ ] Train and validate model on production data
- [ ] Deploy explainability panel in React frontend
- [ ] Add model monitoring dashboard
- [ ] Train CHWs on using explainability insights

### Medium Term
- [ ] Collect real-world predictions for model retraining
- [ ] Add demographic-based risk adjustments
- [ ] Integrate with EHR systems
- [ ] Create model performance reports

### Long Term
- [ ] Federated learning for multi-clinic model training
- [ ] A/B testing of different ML models
- [ ] Integration with global maternal health datasets
- [ ] Continuous model improvement pipeline

---

## 📞 Support

For issues or questions:
1. Check API docs at `/docs`
2. Review model training logs
3. Check database for explanation history
4. Contact development team with error details

---

**Status**: ✅ Risk Scoring System Ready for Deployment

Generated: March 15, 2026

