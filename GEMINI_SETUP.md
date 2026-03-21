# 🤖 Gemini AI Integration Guide

## Setup Gemini API for Enhanced Recommendations

VitaMom now supports **Google Gemini API** integration to enhance health recommendations with AI-powered insights.

### ✅ Step 1: Get Gemini API Key

1. Go to **[Google AI Studio](https://aistudio.google.com/app/apikeys)**
2. Click **"Create API Key"**
3. Copy the API key
4. Keep it safe! 🔐

### ✅ Step 2: Update .env File

Edit your `.env` file in the project root:

```bash
# LLM Integration (Gemini)
GEMINI_API_KEY=your-api-key-here
GEMINI_MODEL=gemini-pro
AI_ENHANCEMENT_ENABLED=true
```

Replace `your-api-key-here` with the key from Step 1.

### ✅ Step 3: Install Dependencies

```bash
pip install -r backend/requirements.txt
```

This installs:
- `httpx` - for async HTTP requests to Gemini API
- `scikit-learn` - for ML model and feature importance
- Other required packages

### ✅ Step 4: Restart Backend Server

```bash
# Stop current server
Ctrl+C

# Start again
python backend/main.py
```

You should see:
```
✓ Gemini API enabled with model: gemini-pro
```

## 🎯 How It Works

### Before (SHAP Only):
```
Risk Assessment
    ↓
Rule-based recommendations (hardcoded)
→ "Seek medical attention"
→ "Monitor symptoms"
```

### After (SHAP + Gemini):
```
Risk Assessment
    ↓
Rule-based recommendations
    ↓
Gemini Enhancement ✨
→ "Seek urgent medical attention at nearest health facility"
→ "Call emergency hotline immediately: [number]"
→ "In transit, monitor vital signs every 15 minutes"
→ "Bring medical records and ID to hospital"
```

## 🔄 What Gets Enhanced

### 1. **Recommendations**
- ✅ More detailed, actionable steps
- ✅ Specific timelines (when to seek help)
- ✅ Warning signs to watch for
- ✅ Safe self-care measures for pregnancy

### 2. **Explanations** (coming soon)
- Clinical reasoning in simple language
- Why these symptoms are concerning
- What conditions they might indicate

## 📊 API Endpoints

### Test if Gemini is enabled:
```bash
# Check model info
curl http://localhost:8000/api/explainability/model_info
```

Look for:
```json
{
  "status": "ready",
  "model_type": "Gradient Boosting Classifier",
  "explainability": "SHAP TreeExplainer with Gemini Enhancement"
}
```

### Test recommendation enhancement:
```bash
curl -X POST http://localhost:8000/api/explainability/explain \
  -H "Content-Type: application/json" \
  -d '{
    "bleeding": 1,
    "dizziness": 1,
    "fever": 0,
    "abdominal_pain": 0,
    "headache": 0,
    "vomiting": 0,
    "swelling": 0,
    "fatigue": 0
  }'
```

Response will include enhanced recommendations from Gemini.

## ⚙️ Configuration

| Variable | Description | Example |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Your Gemini API key | `AIzaSyD...` |
| `GEMINI_MODEL` | Model to use | `gemini-pro` |
| `AI_ENHANCEMENT_ENABLED` | Enable/disable enhanced mode | `true` |

## 🚦 What Happens Without API Key

If you don't set `GEMINI_API_KEY` or leave it empty:

- ✅ App still works normally
- ✅ SHAP explanations still work
- ✅ Rule-based recommendations still provided
- ℹ️ Enhanced recommendations will be skipped
- Log shows: `⚠️ Gemini API not configured (optional)`

## 🔒 Security Notes

1. **Never commit `.env` with real API keys** to git
2. Add `.env` to `.gitignore` (already done)
3. API keys in `.env.example` should be placeholders
4. In production, use environment variables or secret management service

## 💰 Pricing

Google Gemini API has:
- **Free tier**: 60 requests per minute
- **Paid tier**: Pay per token used

For low usage (testing/demo), it's completely free!

## 📝 Logs

Check logs to see if Gemini is working:

```bash
# Enable verbose logging in .env
LOG_LEVEL=INFO

# Then check backend logs for:
# "✓ Gemini API enabled"
# "✓ Recommendations enhanced with Gemini"
```

## 🆘 Troubleshooting

### Error: "API key invalid"
- Verify API key from [Google AI Studio](https://aistudio.google.com/app/apikeys)
- Check for extra spaces in `.env`
- Restart backend server after updating `.env`

### Error: "Gemini API not available"
- Check internet connection
- Verify API is enabled in Google Cloud Console
- Check if you've exceeded rate limit (60/min)

### Recommendations not enhanced
- Check if `GEMINI_API_KEY` is set
- Check backend logs: `python -u backend/main.py 2>&1`
- Verify API key has permissions

### Still using default recommendations?
- App works fine without Gemini!
- Recommendations still useful from SHAP + rules
- Enhance recommendations manually if needed

## 📚 Further Reading

- [Google AI Studio](https://aistudio.google.com/)
- [Google Generative AI API Docs](https://ai.google.dev/docs)
- [SHAP Documentation](https://shap.readthedocs.io/)
- [FastAPI Async Guide](https://fastapi.tiangolo.com/async-sql-databases/)
