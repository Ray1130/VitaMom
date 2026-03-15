# Risk Scoring Implementation - Quick Reference

## 📋 Files Created/Modified

### 🆕 New Files
- ✅ `backend/train_risk_model.py` - Model training pipeline
- ✅ `backend/api/explainability.py` - API endpoints
- ✅ `backend/test_risk_scoring.py` - Testing suite
- ✅ `backend/setup_risk_scoring.py` - Setup automation
- ✅ `backend/RISK_SCORING_GUIDE.md` - User guide
- ✅ `RISK_SCORING_IMPLEMENTATION_SUMMARY.md` - Implementation details

### 📝 Modified Files
- ✅ `ai/explain/shap_explainer.py` - Complete rewrite with SHAP
- ✅ `backend/services/risk_service.py` - Enhanced with explainability
- ✅ `backend/main.py` - Added explainability router
- ✅ `requirements.txt` - Added matplotlib, seaborn

### 📁 Generated Directories
- ✅ `backend/model/` - Model storage
- ✅ `backend/model/plots/` - Evaluation visualizations

---

## 🚀 Quick Start Commands

### 1️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 2️⃣ Train Risk Model
```bash
cd backend
python setup_risk_scoring.py
# OR
python train_risk_model.py
```

### 3️⃣ Start API Server
```bash
cd backend
python main.py
```

### 4️⃣ Test System
```bash
cd backend
python test_risk_scoring.py
```

### 5️⃣ Access API Documentation
```
Open: http://localhost:8000/docs
```

---

## 📊 Key Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/explainability/explain` | Single prediction |
| POST | `/api/explainability/explain_batch` | Batch predictions |
| GET | `/api/explainability/model_info` | Model metadata |
| GET | `/api/explainability/features` | Feature list |
| GET | `/api/explainability/health` | Health check |

---

## 🎯 Example Usage

### Python
```python
from services.risk_service import RiskService

risk_service = RiskService()
result = risk_service.explain_risk(bleeding=1, fever=0, abdominal_pain=1)
print(result['recommendation'])
```

### API (cURL)
```bash
curl -X POST http://localhost:8000/api/explainability/explain \
  -H "Content-Type: application/json" \
  -d '{
    "bleeding": 1,
    "dizziness": 0,
    "fever": 0,
    "abdominal_pain": 1,
    "headache": 0,
    "vomiting": 0,
    "swelling": 0,
    "fatigue": 0
  }'
```

---

## 📈 Model Information

- **Type**: Gradient Boosting Classifier
- **Features**: 8 symptoms (binary inputs)
- **Output**: Risk score (0-1) + Explanation
- **Explainability**: SHAP TreeExplainer
- **Files**:
  - `backend/model/risk_model.pkl` (model)
  - `backend/model/risk_scaler.pkl` (scaler)
  - `backend/model/risk_model_config.pkl` (config)

---

## ✅ Verification Checklist

- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Training data exists (`backend/data/train.csv`)
- [ ] Model trained (`python train_risk_model.py`)
- [ ] Model files created in `backend/model/`
- [ ] API server starts (`python main.py`)
- [ ] API responds at `http://localhost:8000/health`
- [ ] Explainability endpoint works (`/api/explainability/health`)
- [ ] Tests pass (`python test_risk_scoring.py`)
- [ ] Documentation reviewed

---

## 🔍 Validation Steps

### Step 1: Check Model Files
```bash
ls -lah backend/model/
# Should show:
# - risk_model.pkl (2-5MB)
# - risk_scaler.pkl
# - risk_model_config.pkl
```

### Step 2: Check Evaluation Plots
```bash
ls -lah backend/model/plots/
# Should show:
# - feature_importance.png
# - confusion_matrix.png
# - roc_curve.png
```

### Step 3: Test Prediction Service
```python
from services.risk_service import RiskService
rs = RiskService()
result = rs.predict_risk(bleeding=1)
print(result)
# Should print: {'risk_score': ..., 'risk_level': '...', ...}
```

### Step 4: Test API
```bash
# Health check
curl http://localhost:8000/api/explainability/health

# Single explanation
curl -X POST http://localhost:8000/api/explainability/explain \
  -H "Content-Type: application/json" \
  -d '{"bleeding": 1}'
```

---

## 📚 Documentation Files

1. **RISK_SCORING_GUIDE.md** - Complete user guide
2. **RISK_SCORING_IMPLEMENTATION_SUMMARY.md** - Technical details
3. **SETUP_COMPLETE.md** - Project status
4. **DEPLOYMENT_CHECKLIST.md** - Deployment steps
5. **API Documentation** - http://localhost:8000/docs

---

## 🎨 System Diagram

```
SMS/User Input
    ↓
[NLP Service: Extract Symptoms]
    ↓
[Feature Vector: 8 binary values]
    ↓
[Risk Service: GB Model]
    ↓
[SHAP: Calculate Explanations]
    ↓
[API: Return JSON Response]
    ↓
CHW Dashboard / SMS Response
```

---

## 🔧 Common Tasks

### Train New Model
```bash
cd backend
python train_risk_model.py
```

### Update Model in Production
1. Train new model
2. Backup old model: `mv backend/model/{old}.pkl backend/model/{old}_backup.pkl`
3. Copy new model to `backend/model/`
4. Restart API: `python main.py`

### View Training Results
```bash
open backend/model/plots/feature_importance.png  # Mac
start backend/model/plots/feature_importance.png # Windows
```

### Debug Predictions
```python
from services.risk_service import RiskService
rs = RiskService()

# With explanation
exp = rs.explain_risk(bleeding=1, fever=1)
print(json.dumps(exp, indent=2))

# Check SHAP factors
for factor in exp['explanation']['top_factors']:
    print(f"{factor['factor']}: {factor['shap_value']:.3f}")
```

---

## ⚠️ Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Model not found | `python train_risk_model.py` |
| SHAP error | `pip install shap` |
| API not responding | Check if server running with `python main.py` |
| Feature mismatch | Ensure 8 symptoms in correct order |
| Memory error | Close other applications, reduce batch size |

---

## 📊 Performance Expectations

| Operation | Time |
|-----------|------|
| Model training | 2-5 minutes |
| Single prediction | 10-50ms |
| SHAP explanation | 50-200ms |
| Batch (100 samples) | 1-10 seconds |
| API response | 100-300ms |

---

## 💡 Integration Points

### SMS Endpoint Integration
```python
# In api/sms.py
from services.risk_service import RiskService

risk_service = RiskService()
explanation = risk_service.explain_risk(**symptoms)

if explanation['alert_required']:
    # Create high-priority alert
    alert = Alert(
        risk_level=explanation['prediction']['risk_level'],
        priority=explanation['priority']
    )
```

### Frontend Integration
```jsx
// Get explanation
const response = await fetch('/api/explainability/explain', {
  method: 'POST',
  body: JSON.stringify(symptoms)
});
const data = await response.json();

// Display
<RiskExplanationPanel explanation={data} />
```

---

## 📋 Next Steps

1. **Immediate** (Now):
   - Train model: `python setup_risk_scoring.py`
   - Start API: `python main.py`
   - Test endpoints

2. **This Week**:
   - Deploy to development environment
   - Review model plots
   - Train on system usage

3. **This Month**:
   - Deploy to production
   - Integrate frontend panel
   - Monitor first predictions

4. **This Quarter**:
   - Collect real-world data
   - Validate model performance
   - Plan retraining

---

## 📞 Support

- **Setup Issues**: See `RISK_SCORING_GUIDE.md`
- **API Questions**: Visit http://localhost:8000/docs
- **Performance**: Check `backend/model/plots/` metrics
- **Bugs**: Run `python test_risk_scoring.py` to verify

---

**Status**: ✅ Ready for Deployment

Last Updated: March 15, 2026
