## AI Observability Service (FastAPI)

Tracks AI API usage (model, tokens, latency, status, cost estimate) and exposes simple metrics. Supports OpenAI (or a stub for local testing). Data stored in PostgreSQL.

### Run with Docker
1) Set environment in `.env` (not uploaded to github for security reason):
```
AI_PROVIDER=openai        # or stub
OPENAI_API_KEY=YOUR_KEY   # required if AI_PROVIDER=openai
DATABASE_URL=postgresql+psycopg://aiobs:aiobs@db:5432/aiobs
```
2) Start:
```
docker compose up --build -d
```
3) Endpoints:
- Health: `GET http://localhost:8000/healthz`
- Chat completion: `POST http://localhost:8000/v1/chat/completions`
- Metrics summary: `GET http://localhost:8000/metrics/summary`
- Daily metrics: `GET http://localhost:8000/metrics/daily?days=7`

### Quick test (PowerShell)
```
curl.exe http://localhost:8000/healthz
$body = @{ model="gpt-4o-mini"; messages=@(@{role="user"; content="hello"}) } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8000/v1/chat/completions -Method Post -ContentType "application/json" -Body $body
curl.exe http://localhost:8000/metrics/summary
```

### What gets logged
- Timestamp, provider, model
- Prompt hash/preview (truncated)
- Token usage
- Estimated cost (simple 1K-token price map)
- Latency (ms), success/error, HTTP status

### Notes
- Keep `OPENAI_API_KEY` in `.env` only. `.env` is gitignored.
- Default provider is `stub` unless `AI_PROVIDER=openai` is set.
- Base URL: `OPENAI_BASE_URL=https://api.openai.com/v1` (change only if using a proxy).

### Local (no Docker) optional
```
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

