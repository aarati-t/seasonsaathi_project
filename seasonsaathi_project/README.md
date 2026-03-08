# SeasonSaathi Demo Project

This is a hackathon-ready single-feature prototype for **Soil Decision Confidence Engine**.

## Feature implemented
- Farm Context Profiler
- Risk Clustering Engine
- Soil Decision Confidence System
- Human + Soil Safe Machine Advisor
- Bedrock primary path + rule-based fallback
- Idempotency + retry-with-backoff + CloudWatch metrics hooks

## Local run

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example .env
python run_local.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open:
- Frontend: http://localhost:5173
- API docs: http://localhost:8000/docs

## Local mode notes
Set `USE_BEDROCK=false` and `USE_DYNAMODB=false` to run fully offline with in-memory seed data.

## AWS deployment path
1. Build frontend using `npm run build`
2. Upload `frontend/dist` to S3 and front with CloudFront
3. Zip backend for Lambda or deploy FastAPI via Lambda + Mangum
4. Create API Gateway HTTP API -> Lambda
5. Create DynamoDB tables and seed data
6. Enable Bedrock access for Nova Lite
7. Add CloudWatch alarms from `deploy/cloudwatch_alarms.sh`

## Lambda packaging
```bash
cd backend
pip install -r requirements.txt -t package
xcopy app package\app /E /I
copy run_local.py package\
cd package
powershell Compress-Archive -Path * -DestinationPath ..\backend.zip -Force
```

Handler:
`app.main.handler`

## Fallback logic
Pipeline:
- Risk engine always computes score locally
- LLM explanation is attempted with retry (0.1, 0.2, 0.4 sec)
- If Bedrock fails/slow/unavailable, rule-based fallback returns a safe explanation
- User always gets a response

## DynamoDB config
Tables:
- `SeasonSaathiFarmProfiles`
- `SeasonSaathiWeatherMock`
- `SeasonSaathiFallbackRules`
- `farmer_history`
- `SeasonSaathiRequestTracker` (TTL enabled)
