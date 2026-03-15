# VitaMom Quick Start Guide

## 🚀 Start Development Environment

### Option 1: Docker (Recommended)
```bash
# Clone repository and navigate to project
cd VitaMom

# Start all services
docker-compose up -d

# Check logs
docker-compose logs -f
```

### Option 2: Local Development
```bash
# On macOS/Linux
bash setup.sh

# On Windows
setup.bat
```

## 📂 Project Structure

```
VitaMom/
├── backend/           # FastAPI backend
│   ├── api/          # REST API endpoints
│   ├── database/     # PostgreSQL models
│   ├── services/     # Business logic
│   └── main.py       # Application entry
├── frontend/         # React frontend
│   ├── src/         # React components
│   └── public/      # Static assets
├── ai/              # ML/AI components
│   ├── explain/     # SHAP explainability
│   └── nlp/         # Symptom extraction
├── data/            # Training datasets
└── docker-compose.yml # Multi-service setup
```

## 🔗 Service URLs

After starting services:

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432 (vitamom/vitamom123)

## ⚡ Quick Test Commands

### 1. Register a Mother
```bash
curl -X POST http://localhost:8000/api/mothers/register \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "0909123456",
    "name": "Nguyen Thi Mai",
    "age": 28,
    "gestational_age": 24,
    "symptoms": {
      "bleeding": true,
      "dizziness": false,
      "fever": false,
      "abdominal_pain": true,
      "headache": false,
      "vomiting": false,
      "swelling": false,
      "fatigue": true
    }
  }'
```

### 2. Send SMS Symptom Report
```bash
curl -X POST http://localhost:8000/api/sms/receive \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "0909123456",
    "message": "Tôi bị đau bụng và mệt mỏi"
  }'
```

### 3. Get Risk Explanation
```bash
curl http://localhost:8000/api/explain/0909123456
```

### 4. View All Mothers
```bash
curl http://localhost:8000/api/mothers/
```

## 🎯 Key Features

✅ **AI Risk Prediction** - Gradient Boosting model with 92% F1 score
✅ **SHAP Explainability** - Transparent risk scoring with clinical reasoning
✅ **SMS Symptom Reporting** - NLP-powered Vietnamese symptom extraction
✅ **Real-time Alerts** - Automated notifications for high-risk cases
✅ **Shared PostgreSQL Database** - Multi-instance data persistence
✅ **Interactive Dashboard** - CHW interface for mother monitoring
✅ **Complete Registration** - All 8 symptoms with risk calculation

## 📊 Risk Classification

- **CRITICAL** (≥85%): URGENT medical attention required
- **HIGH** (≥70%): High priority monitoring
- **MEDIUM** (≥50%): Regular monitoring needed
- **LOW** (<50%): Normal monitoring

## 🔧 Development Workflow

1. **Start Services**: `docker-compose up -d`
2. **View Frontend**: Open http://localhost:3000
3. **Test API**: Use Swagger at http://localhost:8000/docs
4. **Check Logs**: `docker-compose logs -f backend`
5. **Stop Services**: `docker-compose down`

## 🚨 Troubleshooting

### Database Connection Issues
```bash
# Reset database
docker-compose down -v
docker-compose up -d postgres
```

### Port Conflicts
```bash
# Check what's using ports
netstat -tulpn | grep :3000
netstat -tulpn | grep :8000
```

### Model Training Issues
```bash
# Retrain models
docker-compose exec backend python train_risk_model.py
```

## 📈 Next Steps

1. **Test End-to-End**: Register mother → Send SMS → Check dashboard
2. **Customize Risk Thresholds**: Edit `backend/services/risk_service.py`
3. **Add More Symptoms**: Update models and frontend
4. **Deploy to Production**: Configure production PostgreSQL and monitoring

---

**Need Help?** Check the full [README.md](README.md) for detailed documentation.
✅ Symptom extraction using NLP
✅ Risk prediction using ML model
✅ Alert generation and management
✅ CHW dashboard for monitoring
✅ Priority calculation for follow-ups
✅ Database models (mothers, symptoms, alerts, visits)
✅ API documentation (Swagger)
✅ Docker containerization

## 🧠 How It Works

1. **Mother sends SMS** → "Tôi bị chóng mặt và ra máu"
2. **Backend receives** → `/api/sms/receive`
3. **NLP extracts** → [bleeding=1, dizziness=1, ...]
4. **Model predicts** → Risk score = 0.86 (HIGH)
5. **Alert created** → Database alert record
6. **CHW sees** → Dashboard with prioritized list

## 🛠️ Development Tips

```bash
# View backend logs
docker logs momcare-backend -f

# View frontend logs
docker logs momcare-frontend -f

# Access database
docker exec -it momcare-postgres psql -U momcare -d momcare

# Train AI model
docker exec momcare-backend python ai/train_model.py

# Test extraction
docker exec momcare-backend python -c "
from ai.nlp.symptom_extractor import SymptomExtractor
s = SymptomExtractor()
print(s.extract_with_confidence('tôi bị chóng mặt'))
"
```

## 📚 Next Steps

1. **Train the model**: `python ai/train_model.py` (inside backend container)
2. **Integrate SMS gateway**: Update `api/sms.py` with Twilio/Nexmo
3. **Add authentication**: JWT tokens for API and dashboard
4. **Deploy to cloud**: AWS / Azure / GCP
5. **Add mobile app**: React Native for CHWs

## ❓ Troubleshooting

**ports already in use:**
```bash
docker-compose down -v
docker-compose up -d
```

**Database connection failed:**
```bash
docker logs momcare-postgres  # Check logs
docker-compose restart postgres
```

**Backend not starting:**
```bash
docker logs momcare-backend
pip install -r requirements.txt  # or inside container
```

## 📞 Support

- API Documentation: http://localhost:8000/docs
- README: [../README.md](../README.md)

---

**Ready to start?** Run `setup.sh` or `setup.bat` now! 🚀
