# Quick Start Guide

## Prerequisites

- Python 3.11+
- Docker & Docker Compose
- WhatsApp Business Account with Cloud API access
- Meta Developer account

## 5-Minute Setup (Local Development)

### 1. Clone and Setup

```bash
cd d:\chatbot

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example to .env
copy .env.example .env

# Edit .env with your WhatsApp credentials
# Get these from Meta Developer Dashboard (see README.md for details)
```

### 3. Start Services with Docker Compose

```bash
cd docker

# Start PostgreSQL, Redis, and app
docker-compose up -d

# Wait 30 seconds for services to be healthy
docker ps

# Seed database with sample data
docker exec chatbot_app python seed_db.py
```

### 4. Test the Application

```bash
# Health check
curl http://localhost:8000/health

# View API docs
open http://localhost:8000/docs
```

### 5. Configure WhatsApp Webhook

For local testing with ngrok:

```bash
# Terminal 1: Already running from docker-compose
# Terminal 2: Create ngrok tunnel
ngrok http 8000
# Copy the https URL: https://abc123.ngrok.io

# Terminal 3: Go to Meta Developer Dashboard
# WhatsApp > Configuration > Webhook URL
# Set: https://abc123.ngrok.io/webhook
# Verify Token: (use from your .env WEBHOOK_VERIFY_TOKEN)

# Now test by sending "Hi" to your WhatsApp number!
```

## Project Structure Quick Reference

```
app/
├── main.py                  # FastAPI app entry
├── config.py                # Configuration settings
├── database.py              # Database setup
├── models/                  # SQLAlchemy models (departments, products, spocs, etc.)
├── schemas/                 # Pydantic request/response models
├── routes/                  # API endpoints (webhook, health)
├── services/                # Business logic (whatsapp, conversation state)
└── utils/                   # Logging and utilities
```

## Key Files to Know

| File | Purpose |
|------|---------|
| `.env` | Configuration (credentials, tokens) |
| `seed_db.py` | Initialize database with sample data |
| `docker/docker-compose.yml` | Local development services |
| `app/services/whatsapp_service.py` | WhatsApp API communication |
| `app/services/conversation_service.py` | Multi-level selection logic |
| `app/routes/webhook.py` | WhatsApp message receiving endpoint |

## Testing the Flow

### Manual Testing

1. Send "Hi" to your WhatsApp number
2. Select a department from the buttons
3. Select a product
4. View SPOC details
5. Send "Hi" again to start over

### API Testing

```bash
# Test webhook (simulating WhatsApp message)
curl -X POST http://localhost:8000/webhook/messages \
  -H "Content-Type: application/json" \
  -d '{
    "object": "whatsapp_business_account",
    "entry": [{
      "changes": [{
        "value": {
          "messaging_product": "whatsapp",
          "metadata": {"phone_number_id": "123"},
          "contacts": [{"wa_id": "1234567890"}],
          "messages": [{
            "from": "1234567890",
            "id": "msg_1",
            "type": "text",
            "text": {"body": "Hi"}
          }]
        }
      }]
    }]
  }'
```

## Common Commands

```bash
# View logs
docker-compose logs -f app

# Connect to database
docker exec -it chatbot_postgres psql -U chatbot_user -d chatbot_db

# Restart services
docker-compose restart

# Stop services
docker-compose down

# View containers
docker-compose ps

# Execute command in app container
docker exec chatbot_app python <command>
```

## Conversation Flow

```
User sends "Hi"
      ↓
Bot shows 5 Department buttons
      ↓
User selects Department
      ↓
Bot shows 5 Product buttons for that department
      ↓
User selects Product
      ↓
Bot displays SPOC details (Name, Email, Phone, Designation)
      ↓
User can send "Hi" again to restart or ask for more info
```

## Troubleshooting Quick Fixes

| Problem | Solution |
|---------|----------|
| `connection refused` | Make sure docker-compose services are running: `docker-compose ps` |
| Webhook not receiving messages | Check ngrok tunnel is active, URL is set in Meta Dashboard, and `.env` has correct credentials |
| Database empty | Run `docker exec chatbot_app python seed_db.py` |
| Port 8000 in use | `docker-compose down` or use different port in `.env` |
| App crashes on startup | Check `.env` has all required variables, especially WhatsApp tokens |

## Next Steps

1. ✅ **Local Testing Done** → Test real WhatsApp integration with ngrok
2. **Get Real WhatsApp Access** → Register actual phone number in Meta Dashboard
3. **Deploy to Docker** → Build production image and push to registry
4. **Deploy to Kubernetes** → Use k8s manifests for production deployment
5. **Monitor & Scale** → Set up logging, monitoring, and auto-scaling

## Need More Help?

- **WhatsApp Setup**: See "WhatsApp API Setup" in README.md
- **Docker Deployment**: See "Docker Deployment" in README.md
- **Kubernetes Deployment**: See "Kubernetes Deployment" in README.md
- **Troubleshooting**: See "Troubleshooting" section in README.md
- **API Reference**: View at http://localhost:8000/docs when running

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/` | Root endpoint |
| `POST` | `/webhook/messages` | Receive WhatsApp messages |
| `GET` | `/webhook/messages` | Webhook verification |
| `GET` | `/health` | Health check |
| `GET` | `/health/ready` | Readiness check |
| `GET` | `/docs` | Swagger UI documentation |
| `GET` | `/redoc` | ReDoc documentation |

---

**Ready to test?** Send "Hi" to your WhatsApp number and start selecting departments!
