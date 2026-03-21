# VitaMom - AI-Powered Pregnancy Risk Prediction System

A comprehensive healthcare system designed to monitor pregnant mothers in resource-limited settings using SMS/USSD/IVR channels, AI-based risk prediction with explainability, real-time analytics dashboard, and clinical decision support for Community Health Workers.

## 📋 Project Overview

VitaMom helps Community Health Workers (CHWs) identify and prioritize high-risk pregnancies through:
- **SMS/USSD/IVR channels** for pregnant mothers to report symptoms anytime
- **Advanced NLP processing** to extract 8 key symptoms from unstructured Vietnamese text
- **Gradient Boosting model** with SHAP explainability for transparent risk prediction
- **Real-time risk scoring** with AI-enhanced clinical recommendations
- **Interactive analytics dashboard** for data visualization and monitoring
- **Clinical decision support** with symptom-specific temporary solutions
- **Shared PostgreSQL database** accessible across multiple instances

## 🚀 Key Features

### 🤖 AI-Powered Risk Assessment & Clinical Guidance
- **8 Symptom Analysis**: Bleeding, dizziness, fever, abdominal pain, headache, vomiting, swelling, fatigue
- **SHAP Explainability**: Understand why each prediction was made
- **Risk Levels**: LOW (<50%), MEDIUM (50-70%), HIGH (70-85%), CRITICAL (≥85%)
- **AI Clinical Analysis**: Google Gemini-powered detailed explanations with actionable temporary solutions
- **Symptom-Specific Guidance**: Immediate actions for each symptom combination (positioning, hydration, monitoring)
- **Fallback Support**: Detailed clinical guidance even when AI services are unavailable

### 📊 Analytics Dashboard
- **Real-time Statistics**: Total mothers, alerts, risk distributions, symptom frequencies
- **Risk Timeline**: Historical risk trends and alert patterns
- **Demographic Analysis**: Age groups, gestational weeks distribution
- **High-Risk Monitoring**: Priority list of mothers requiring immediate attention
- **Interactive Charts**: Visual data representation for better decision-making

### 📱 SMS Symptom Reporting
- **Natural Language Processing**: Extract symptoms from Vietnamese SMS
- **Real-time Alerts**: Automatic alerts for high-risk cases (≥70%)
- **Continuous Monitoring**: Mothers can report symptoms anytime
- **Clinical Recommendations**: AI-generated health guidance based on symptoms

### 🖥️ Interactive Dashboard
- **Mother Overview**: View all registered mothers with current risk scores
- **Risk Visualization**: Color-coded risk levels and trend monitoring
- **Alert Management**: Prioritized alerts with URGENT/HIGH/MEDIUM/LOW levels
- **Symptom History**: Track symptom reporting over time
- **Analytics Integration**: Comprehensive data insights and reporting

### 🗄️ Shared Database
- **PostgreSQL Backend**: Centralized data storage
- **Docker Ready**: Easy deployment with persistent data
- **Multi-instance Support**: Multiple CHWs can access same data
- **Data Persistence**: Survives container restarts

## 🏗️ Architecture

```
Pregnant Mother (SMS/USSD/IVR)
              ↓
Communication Gateway
              ↓
FastAPI Backend (Python)
    ├── NLP Service (Transformers)
    ├── Risk Model (Gradient Boosting + SHAP)
    ├── Clinical AI (Google Gemini)
    ├── Analytics Engine (SQLAlchemy Queries)
    ├── Explainability API
    └── SMS Processing
              ↓
PostgreSQL Database (Shared)
              ↓
React Dashboard (Real-time)
    ├── Mother Management
    ├── Risk Visualization
    ├── Analytics Dashboard
    └── Alert System
```

## 📁 Project Structure

```
vitamom/
├── backend/
│   ├── main.py                 # FastAPI application with explainability
│   ├── api/
│   │   ├── sms.py             # SMS symptom reporting
│   │   ├── mothers.py         # Mother registration & management
│   │   ├── alerts.py          # Alert management
│   │   ├── explainability.py  # SHAP explainability API
│   │   └── analytics.py       # Analytics dashboard API
│   ├── services/
│   │   ├── nlp_service.py     # NLP symptom extraction
│   │   ├── risk_service.py    # Risk prediction service
│   │   ├── priority_service.py# Priority scoring
│   │   └── gemini_service.py  # Google Gemini AI integration
│   ├── database/
│   │   ├── models.py          # SQLAlchemy models
│   │   └── db.py              # Database configuration
│   ├── ai/
│   │   ├── clinical_prompt.md # Detailed clinical decision support
│   │   ├── train_model.py     # Model training pipeline
│   │   └── explain/
│   │       └── shap_explainer.py # SHAP explainability engine
│   ├── symptom_nlp_model/     # Pre-trained NLP model
│   └── model/                 # Risk prediction models
│       ├── risk_model.pkl
│       ├── risk_scaler.pkl
│       └── risk_model_config.pkl
├── frontend/
│   ├── src/
│   │   ├── App.js            # Main React app
│   │   ├── Register.jsx      # Mother registration with 8 symptoms
│   │   ├── Dashboard.jsx     # CHW dashboard
│   │   ├── Analytics.jsx     # Analytics dashboard component
│   │   └── components/       # Reusable components
│   ├── public/
│   └── package.json
├── docker-compose.yml         # Multi-service Docker setup
└── requirements.txt           # Python dependencies
```

## 🛠️ Technology Stack

### Backend
- **FastAPI**: High-performance async web framework
- **SQLAlchemy**: ORM for database operations
- **PostgreSQL**: Shared relational database
- **Transformers**: NLP processing (Hugging Face)
- **Scikit-learn**: Machine learning models
- **SHAP**: Model explainability
- **Pydantic**: Data validation

### Frontend
- **React**: User interface framework
- **CSS3**: Responsive styling
- **Fetch API**: HTTP client for API calls

### AI/ML
- **Gradient Boosting Classifier**: Risk prediction model
- **SHAP TreeExplainer**: Model interpretability
- **Google Gemini AI**: Enhanced clinical explanations and recommendations
- **Transformers Pipeline**: Symptom extraction from Vietnamese text
- **Clinical Prompt System**: Symptom-specific decision support guidance
- **StandardScaler**: Feature normalization

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-service orchestration
- **PostgreSQL**: Persistent data storage
- **Redis**: Optional caching layer

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 16+ (for local frontend development)
- Python 3.11+ (for local backend development)

### 1. Clone Repository
```bash
git clone <repository-url>
cd vitamom
```

### 2. Start with Docker (Recommended)
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Access services:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

### 3. Local Development Setup

#### Backend Setup
```bash
cd backend
pip install -r requirements.txt

# Set environment variables
export DATABASE_TYPE=postgresql
export DATABASE_URL=postgresql://momcare:momcare123@localhost:5432/momcare

# Train risk model (optional - pre-trained model included)
python train_risk_model.py

# Start server
uvicorn main:app --reload
```

#### Frontend Setup
```bash
cd frontend
npm install
npm start
```

#### Database Setup
```bash
# Install PostgreSQL locally or use Docker
docker run -d --name postgres \
  -e POSTGRES_USER=momcare \
  -e POSTGRES_PASSWORD=momcare123 \
  -e POSTGRES_DB=momcare \
  -p 5432:5432 postgres:15-alpine
```

## 📊 API Documentation

### Core Endpoints

#### Mother Registration
```http
POST /api/mothers/register
Content-Type: application/json

{
  "phone": "0909123456",
  "name": "Nguyen Thi Mai",
  "age": 28,
  "weeks_pregnant": 32,
  "previous_complications": false,
  "distance_to_clinic": 5.5,
  "bleeding": 0,
  "dizziness": 0,
  "fever": 0,
  "abdominal_pain": 0,
  "headache": 0,
  "vomiting": 0,
  "swelling": 0,
  "fatigue": 0
}
```

#### SMS Symptom Reporting
```http
POST /api/sms/receive
Content-Type: application/json

{
  "phone": "0909123456",
  "message": "Tôi bị đau bụng và chóng mặt"
}
```

#### Risk Explainability
```http
POST /api/explainability/explain
Content-Type: application/json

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

#### Analytics Dashboard
```http
GET /api/analytics/statistics
GET /api/analytics/risk-timeline
GET /api/analytics/high-risk-mothers
```

#### Get All Mothers
```http
GET /api/mothers
```

#### Get Alerts
```http
GET /api/alerts?status=HIGH
```

## 🎯 Usage Examples

### 1. Register New Mother
```bash
curl -X POST "http://localhost:8000/api/mothers/register" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "0909123456",
    "name": "Nguyen Thi Mai",
    "age": 28,
    "weeks_pregnant": 32,
    "previous_complications": false,
    "distance_to_clinic": 5.5,
    "bleeding": 0,
    "dizziness": 0,
    "fever": 0,
    "abdominal_pain": 0,
    "headache": 0,
    "vomiting": 0,
    "swelling": 0,
    "fatigue": 0
  }'
```

### 2. SMS Symptom Report
```bash
curl -X POST "http://localhost:8000/api/sms/receive" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "0909123456",
    "message": "Tôi bị ra máu và đau bụng dữ dội"
  }'
```

### 3. Get Risk Explanation
```bash
curl -X POST "http://localhost:8000/api/explainability/explain" \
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

### 4. Get Analytics Statistics
```bash
curl -X GET "http://localhost:8000/api/analytics/statistics" \
  -H "accept: application/json"
```

### 5. Get Risk Timeline
```bash
curl -X GET "http://localhost:8000/api/analytics/risk-timeline" \
  -H "accept: application/json"
```

### 6. Get High-Risk Mothers
```bash
curl -X GET "http://localhost:8000/api/analytics/high-risk-mothers" \
  -H "accept: application/json"
```

## 🤖 AI Model Details

### Risk Prediction Model
- **Algorithm**: Gradient Boosting Classifier
- **Features**: 8 binary symptoms
- **Training Data**: 640 pregnancy symptom records
- **Performance**: F1-Score: 0.92, ROC-AUC: 0.99
- **Thresholds**:
  - CRITICAL: ≥85% (URGENT priority)
  - HIGH: ≥70% (HIGH priority)
  - MEDIUM: ≥50% (MEDIUM priority)
  - LOW: <50% (LOW priority)

### SHAP Explainability
- **Method**: TreeExplainer for gradient boosting
- **Output**: Feature contributions, clinical reasoning, recommendations
- **Transparency**: Understand model decisions for clinical trust

### Google Gemini AI Integration
- **Service**: Google Gemini 2.0 Flash API
- **Purpose**: Enhanced clinical explanations and recommendations
- **Features**: Symptom-specific guidance, immediate actions, medical reasoning
- **Fallback**: Detailed clinical prompt system when API unavailable
- **Rate Limiting**: Graceful degradation with local clinical knowledge

### Clinical Decision Support System
- **Clinical Prompt**: Comprehensive symptom-specific guidance
- **Coverage**: 8 pregnancy symptoms with detailed temporary solutions
- **Content**: Immediate actions, positioning, monitoring, when to seek help
- **Language**: Medical guidance adapted for CHW use
- **Offline Capability**: Works without internet connectivity

### NLP Symptom Extraction
- **Model**: Pre-trained Transformers pipeline
- **Language**: Vietnamese text processing
- **Accuracy**: 85%+ symptom detection
- **Features**: Bleeding, dizziness, fever, abdominal pain, headache, vomiting, swelling, fatigue

## 🔧 Configuration

### Environment Variables
```bash
# Database
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://user:password@host:port/database

# AI Models
MODEL_PATH=./symptom_nlp_model
RISK_MODEL_PATH=./model/risk_model.pkl

# Google Gemini AI (Optional - enhances clinical explanations)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.0-flash

# API
API_HOST=0.0.0.0
API_PORT=8000
```

### Docker Services
- **postgres**: PostgreSQL database (port 5432)
- **backend**: FastAPI application (port 8000)
- **frontend**: React application (port 3000)
- **redis**: Optional caching (port 6379)

## 📈 Monitoring & Analytics

### Health Checks
- **API Health**: `GET /health`
- **Model Health**: `GET /api/explainability/health`
- **Database Health**: Automatic connection monitoring

### Analytics Dashboard
- **Real-time Statistics**: Total mothers, alerts, risk distributions
- **Risk Timeline**: Historical trends and alert patterns
- **Demographic Analysis**: Age groups, gestational weeks distribution
- **Symptom Frequency**: Most common symptoms across population
- **High-Risk Monitoring**: Priority mothers requiring immediate attention

### Metrics
- **Risk Distribution**: Track risk levels across mothers
- **Alert Response Time**: Monitor CHW response times
- **SMS Processing**: NLP accuracy and processing time
- **Model Performance**: Prediction accuracy over time
- **Clinical Guidance**: Usage of AI-enhanced explanations

## 🔒 Security & Privacy

- **Data Encryption**: All sensitive data encrypted at rest
- **Access Control**: Role-based access for CHWs and admins
- **Audit Logging**: All API calls and predictions logged
- **GDPR Compliance**: Data minimization and consent management
- **HIPAA Ready**: Healthcare data protection standards

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Community Health Workers for invaluable domain expertise
- Open-source ML libraries (scikit-learn, SHAP, Transformers)
- Google Gemini AI for enhanced clinical decision support
- Healthcare partners for clinical validation
- FastAPI and React communities
- Maternal health organizations for symptom guidance and protocols

## 📞 Support

For support and questions:
- **Documentation**: [API Docs](http://localhost:8000/docs)
- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)

---

**VitaMom** - Bringing AI-powered healthcare with clinical decision support to underserved communities 🌟
│   │   ├── symptom_extractor.py
│   │   └── symptom_dict.json  # Vietnamese/English symptoms
│   └── explain/
│       └── shap_explainer.py  # Model explainability
├── data/
│   ├── synthetic_dataset.csv  # Training data
│   └── seed_data.csv
├── frontend/
│   └── src/
│       ├── Dashboard.jsx      # CHW dashboard
│       ├── Register.jsx       # Mother registration
│       └── MotherDetail.jsx   # Mother detail view
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.9+
- Node.js 16+
- PostgreSQL (if running locally)

### Using Docker

```bash
# Clone repository
git clone https://github.com/your-repo/momcare-ai.git
cd momcare-ai

# Start all services
docker-compose up -d

# Services will be available at:
# - Backend: http://localhost:8000
# - Frontend: http://localhost:3000
# - Database: localhost:5432
```

### Local Development

```bash
# Python Backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r ../requirements.txt
uvicorn main:app --reload

# React Frontend (in new terminal)
cd frontend
npm install
npm start

# Database
docker run --name momcare-postgres -e POSTGRES_PASSWORD=momcare123 -p 5432:5432 postgres:15
```

## 📊 Data Flow

### 1. Pregnant Mother Reports Symptoms
```
SMS: "Tôi bị chóng mặt và ra máu"
→ Communication Gateway → Backend API
```

### 2. Backend Processes
```
POST /api/sms/receive
{
  "phone": "0909xxx",
  "message": "tôi bị chóng mặt và ra máu"
}
```

### 3. NLP Extraction
```
Text → Symptom Extractor → Vector
"tôi bị chóng mặt và ra máu" → [bleeding=1, dizziness=1, fever=0, pain=0]
```

### 4. Risk Prediction
```
Features: [age, weeks_pregnant, distance, complications, bleeding, dizziness, fever, pain]
Model → Risk Score (0-1)
0.86 = HIGH RISK
```

### 5. Alert Creation
```
Save to Database → Create Alert → CHW Dashboard
```

## 🔧 API Endpoints

### SMS
- `POST /api/sms/receive` - Receive SMS from gateway
- `POST /api/sms/send-reminder` - Send appointment reminder

### Mothers
- `POST /api/mothers/register` - Register new mother
- `GET /api/mothers/{id}` - Get mother details
- `GET /api/mothers` - List all mothers

### Alerts
- `GET /api/alerts` - Get alerts (filterable by status)
- `GET /api/alerts/{id}` - Get alert details
- `POST /api/alerts/{id}/resolve` - Mark alert as resolved
- `POST /api/alerts/{id}/assign` - Assign to CHW

## 🤖 AI Model

### Training
```bash
python ai/train_model.py
```

The model uses:
- **Algorithm**: Logistic Regression
- **Features**: 8 inputs (age, weeks, distance, complications, 4 symptoms)
- **Output**: Probability of high-risk pregnancy (0-1)

### Feature Vector
```python
[37, 20, 5, 1, 1, 1, 0, 0]
 ↑   ↑  ↑  ↑  ↑  ↑  ↑  ↑
age weeks dist prev bleed dizzy fever pain
```

## 📱 Supported Channels

- **SMS**: Free text reporting
- **USSD**: *123#followed by menu
- **IVR**: Voice call in local language

## 🔒 Security

- JWT tokens for API authentication
- HTTPS for all communications
- Database encryption at rest
- Anonymized data in analytics

## 📈 Monitoring

- Prometheus metrics on `/metrics`
- ELK Stack for log aggregation
- Alert on model performance degradation

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test

# Load testing
locust -f locustfile.py
```

## 🎯 Next Steps

1. **Deploy on cloud** (AWS/Azure/GCP)
2. **Integrate SMS gateway** (Twilio/Nexmo)
3. **Mobile app** for CHWs
4. **Advanced NLP** (PhoBERT for Vietnamese)
5. **Model versioning** (MLflow)
6. **A/B testing** of alert thresholds

## 📞 Support

- Documentation: `/docs` (Swagger UI on backend)
- Issues: GitHub Issues
- Email: support@vitamom.vn

## 📄 License

MIT License - See LICENSE file

## 👥 Contributors

- Developed for VitaMom Project
- Healthcare + AI for maternal health in Vietnam

---

**Last Updated**: March 2026
