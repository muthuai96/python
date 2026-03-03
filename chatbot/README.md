# WhatsApp NPCI Chatbot

A production-ready WhatsApp chatbot built with FastAPI, PostgreSQL, and WhatsApp Cloud API that guides users through a multi-level selection flow: departments → products → SPOC (Single Point of Contact) details.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [WhatsApp API Setup](#whatsapp-api-setup)
- [Installation & Local Development](#installation--local-development)
- [Database](#database)
- [Docker Deployment](#docker-deployment)
- [Kubernetes Deployment](#kubernetes-deployment)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

## Features

- ✅ Multi-level interactive selection flow using WhatsApp buttons
- ✅ Department selection (5 NPCI departments)
- ✅ Product selection per department (5 products)
- ✅ SPOC details display (name, email, phone, designation)
- ✅ Conversation state management with 2-hour session timeout
- ✅ Error handling with retry logic (max 3 retries)
- ✅ Message history tracking
- ✅ PostgreSQL persistence layer
- ✅ Redis caching support (optional)
- ✅ Docker and Kubernetes ready
- ✅ Comprehensive logging and monitoring

## Architecture

```
┌─────────────────┐
│   WhatsApp      │
│   Cloud API     │
└────────┬────────┘
         │ Webhook
         ↓
┌─────────────────────────────────┐
│   FastAPI Application           │
│  ├─ /webhook/messages (POST)    │
│  ├─ /webhook/messages (GET)     │
│  ├─ /health                     │
│  └─ /health/ready               │
└────────┬────────────────────────┘
         │
         ├──────────────────┬──────────────────┐
         ↓                  ↓                  ↓
    ┌────────┐         ┌────────┐        ┌────────┐
    │PostgreSQL        │ Redis  │        │ Models │
    │  - Conversation  │ Cache  │        │ Service│
    │  - Departments   │        │        │ Layer  │
    │  - Products      │        │        └────────┘
    │  - SPOCs         │        │
    │  - Messages      │        │
    └────────┘         └────────┘
```

## Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+ (optional, for caching)
- Docker & Docker Compose (for containerized deployment)
- Kubernetes cluster (for production deployment)
- WhatsApp Business Account with Cloud API access
- Registered phone number

## WhatsApp API Setup

### Step 1: Create Meta Developer Account

1. Go to [Meta Developers](https://developers.facebook.com/)
2. Sign up or log in with your Meta account
3. Navigate to [App Dashboard](https://developers.facebook.com/apps)

### Step 2: Create WhatsApp Business Account

1. Click **Create App** → Select **Business** type
2. Choose use case: **"Connect with customers through WhatsApp"**
3. Complete the business verification
4. You'll get:
   - WhatsApp Business Account ID
   - Test Phone Number ID

### Step 3: Register Your Phone Number

#### Option A: Via Dashboard
1. Go to **WhatsApp** > **API Setup**
2. Add your phone number
3. Verify via SMS or voice call

#### Option B: Via API (if already registered)
```bash
curl -X POST 'https://graph.facebook.com/v24.0/<PHONE_NUMBER_ID>/request_code' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -d 'code_method=SMS&language=en_US'

# Then verify with code
curl -X POST 'https://graph.facebook.com/v24.0/<PHONE_NUMBER_ID>/verify_code' \
  -H 'Authorization: Bearer <ACCESS_TOKEN>' \
  -d 'code=<CODE_RECEIVED>'
```

### Step 4: Create System User & Get Permanent Access Token

1. Go to **Business Settings** > **System users**
2. Click **Add** and create a system user
3. Assign permissions:
   - `business_management`
   - `whatsapp_business_messaging`
   - `whatsapp_business_management`
4. Generate token (select "Never expire" for permanent)
5. **Copy and save this token securely**

### Step 5: Configure Webhook

#### For Local Testing (using ngrok):

```bash
# 1. Download and install ngrok: https://ngrok.com
# 2. Start ngrok tunnel
ngrok http 8000

# You'll get: https://abc123.ngrok.io -> http://localhost:8000
```

#### In Meta Dashboard:

1. Go to **WhatsApp** > **Configuration**
2. Under **Webhook URL**, enter:
   - URL: `https://yourdomain.com/webhook` (or ngrok URL for testing)
   - Verify Token: `my_secure_webhook_token_2024` (any string you choose)
3. Click **Verify and Save**
4. Subscribe to webhook events:
   - ✅ `messages`
   - ✅ `message_status`
   - ✅ `message_template_status_update`

### Step 6: Get Your Credentials

From Meta Dashboard, collect:
- **WHATSAPP_ACCESS_TOKEN**: System user token (starts with `EAAJB...`)
- **WHATSAPP_PHONE_NUMBER_ID**: Your phone number's ID
- **WHATSAPP_BUSINESS_ACCOUNT_ID**: Your WABA ID
- **WEBHOOK_VERIFY_TOKEN**: Token you created in Step 5

## Installation & Local Development

### 1. Clone Repository

```bash
cd d:\chatbot
```

### 2. Create Environment File

```bash
cp .env.example .env
```

Edit `.env` with your WhatsApp credentials:

```env
DATABASE_URL=postgresql+asyncpg://chatbot_user:chatbot_password@localhost:5432/chatbot_db
WHATSAPP_ACCESS_TOKEN=EAAJB...
WHATSAPP_PHONE_NUMBER_ID=106540352242922
WHATSAPP_BUSINESS_ACCOUNT_ID=215589313241560883
WEBHOOK_VERIFY_TOKEN=my_secure_webhook_token_2024
WEBHOOK_URL=https://yourdomain.com/webhook
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### 3. Install Dependencies

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Set Up Database

```bash
# Using Docker Compose (recommended):
cd docker
docker-compose up -d postgres redis

# Or use existing PostgreSQL instance
# Update DATABASE_URL in .env
```

### 5. Initialize Database & Seed Data

```bash
python seed_db.py
```

This will:
- Create all tables
- Insert 5 departments
- Insert 5 products per department
- Insert SPOC details for each product

### 6. Run Application

```bash
# Development (with auto-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or use main.py
python app/main.py
```

Visit:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### 7. Test Webhook Locally (ngrok)

```bash
# In another terminal, start ngrok
ngrok http 8000

# Update Meta Dashboard webhook URL to:
# https://abc123.ngrok.io/webhook
```

Now WhatsApp messages will be forwarded to your local app!

## Database

### Schema Overview

#### Departments
```sql
SELECT id, name, description, is_active FROM departments;
```

#### Products
```sql
SELECT id, name, description, department_id FROM products;
```

#### SPOCs (Single Point of Contact)
```sql
SELECT id, name, email, phone, designation, product_id FROM spocs;
```

#### Conversations
```sql
SELECT id, user_phone_number, current_state, selected_department_id, selected_product_id, 
       is_active, last_interaction_time FROM conversations;
```

#### Messages
```sql
SELECT id, conversation_id, message_type, content, created_at FROM messages;
```

### Conversation States

1. **greeting** - Initial state, waiting for "Hi"
2. **department_selection** - User selecting department
3. **product_selection** - User selecting product
4. **spoc_display** - Showing SPOC details
5. **completed** - Conversation ended

### Session Management

- Sessions expire after **2 hours** of inactivity
- Expired sessions automatically transition to greeting state
- Users can restart with "Hi" at any time
- Max 3 retries for invalid selections before reset

## Docker Deployment

### Build Image

```bash
docker build -f docker/Dockerfile -t whatsapp-chatbot:latest .
```

### Run with Docker Compose (Development)

```bash
cd docker
docker-compose up -d
```

This starts:
- **PostgreSQL 15** on port 5432
- **Redis 7** on port 6379
- **FastAPI App** on port 8000

### Verify Services

```bash
# Check running containers
docker-compose ps

# View logs
docker-compose logs -f app

# Stop services
docker-compose down
```

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it chatbot_postgres psql -U chatbot_user -d chatbot_db

# View tables
\dt

# Seed data
docker exec chatbot_app python seed_db.py
```

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (1.24+)
- kubectl configured
- Docker registry access (update image URL in deployment.yaml)
- Certificate issuer for HTTPS (cert-manager)

### Step 1: Create Secrets

```bash
kubectl apply -f k8s/secrets.yaml

# Or create manually:
kubectl create secret generic app-secrets \
  --from-literal=database-url='postgresql+asyncpg://...' \
  --from-literal=whatsapp-token='EAAJB...' \
  --from-literal=whatsapp-phone-id='...' \
  --from-literal=whatsapp-business-id='...' \
  --from-literal=webhook-token='...'
```

### Step 2: Create ConfigMap

```bash
kubectl apply -f k8s/configmap.yaml
```

### Step 3: Deploy Application

```bash
# Deploy app
kubectl apply -f k8s/deployment.yaml

# Create service
kubectl apply -f k8s/service.yaml

# Create ingress (update domain)
kubectl apply -f k8s/ingress.yaml
```

### Step 4: Verify Deployment

```bash
# Check deployment status
kubectl get deployments
kubectl describe deployment whatsapp-chatbot

# Check pods
kubectl get pods -l app=whatsapp-chatbot

# Check service
kubectl get svc whatsapp-chatbot-service

# View logs
kubectl logs -f deployment/whatsapp-chatbot
```

### Step 5: Scale Deployment

```bash
# Scale to 5 replicas
kubectl scale deployment whatsapp-chatbot --replicas=5

# Check auto-scaling
kubectl get hpa
```

### Step 6: Update Ingress Domain

Edit `k8s/ingress.yaml`:
```yaml
- host: your-actual-domain.com
```

Then apply:
```bash
kubectl apply -f k8s/ingress.yaml
```

## API Documentation

### Endpoints

#### Webhook - Receive Messages
```
POST /webhook/messages
Content-Type: application/json

{
  "object": "whatsapp_business_account",
  "entry": [{
    "changes": [{
      "value": {
        "messaging_product": "whatsapp",
        "metadata": {
          "phone_number_id": "..."
        },
        "contacts": [{
          "profile": {"name": "User Name"},
          "wa_id": "1234567890"
        }],
        "messages": [{
          "from": "1234567890",
          "id": "wamid.xxx",
          "timestamp": "1671087909",
          "type": "text",
          "text": {"body": "Hi"}
        }]
      }
    }]
  }]
}
```

#### Webhook - Verification
```
GET /webhook/messages?hub.mode=subscribe&hub.challenge=123&hub.verify_token=token
```

Response: `123` (echo challenge)

#### Health Check
```
GET /health

Response:
{
  "status": "ok",
  "message": "WhatsApp Chatbot is running"
}
```

#### Readiness Check
```
GET /health/ready

Response:
{
  "status": "ready",
  "message": "Application is ready"
}
```

#### API Documentation
```
GET /docs        # Swagger UI
GET /redoc       # ReDoc
```

## Testing

### Manual Testing with WhatsApp

1. Message the registered WhatsApp number with "Hi"
2. Select a department from the buttons
3. Select a product
4. View SPOC details
5. Message "Hi" again to start over

### API Testing with curl

```bash
# Send test message (local)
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

# Test health
curl http://localhost:8000/health

# Test readiness
curl http://localhost:8000/health/ready
```

### Using ngrok for Testing

```bash
# Terminal 1: Run app
python app/main.py

# Terminal 2: Create tunnel
ngrok http 8000

# In Meta Dashboard: Set webhook URL to ngrok URL
# https://abc123.ngrok.io/webhook

# Now send test messages to WhatsApp number
```

## Troubleshooting

### Webhook Not Receiving Messages

**Problem**: WhatsApp messages not reaching the app

**Solutions**:
1. Verify webhook URL is HTTPS (self-signed certs not supported)
2. Check webhook verify token matches in dashboard and `.env`
3. Ensure app is in **Live** mode (not Development)
4. Check phone number status is **CONNECTED**
5. Verify access token has not expired
6. Check logs: `docker-compose logs -f app`

```bash
# Test webhook from Meta dashboard
# Settings > Webhooks > Test
```

### Database Connection Issues

**Problem**: `connection refused` or `database does not exist`

**Solutions**:
```bash
# Verify PostgreSQL is running
docker ps | grep postgres

# Check database exists
docker exec chatbot_postgres psql -U chatbot_user -l

# Recreate database
docker exec chatbot_postgres dropdb -U chatbot_user chatbot_db
docker exec chatbot_postgres createdb -U chatbot_user chatbot_db

# Re-seed
docker exec chatbot_app python seed_db.py
```

### WhatsApp Messages Not Sending

**Problem**: No response from chatbot

**Solutions**:
1. Check WhatsApp token is valid (not expired)
2. Verify phone number has CONNECTED status
3. Check you opened 24-hour customer service window (reply to test message first)
4. Check logs for API errors:
   ```bash
   docker-compose logs app | grep -i error
   ```
5. Verify rate limits not exceeded

### Port Already in Use

**Problem**: `Address already in use`

**Solutions**:
```bash
# Kill process on port 8000
lsof -i :8000
kill -9 <PID>

# Or use different port
uvicorn app.main:app --port 8001
```

## Environment Variables Reference

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL async connection URL | `postgresql+asyncpg://user:pass@host:5432/db` |
| `WHATSAPP_ACCESS_TOKEN` | Meta system user token | `EAAJB...` |
| `WHATSAPP_PHONE_NUMBER_ID` | Your WhatsApp phone number ID | `106540352242922` |
| `WHATSAPP_BUSINESS_ACCOUNT_ID` | Your WABA ID | `215589313241560883` |
| `WEBHOOK_VERIFY_TOKEN` | Custom webhook verification token | `my_secure_token_2024` |
| `WEBHOOK_URL` | Public webhook endpoint | `https://yourdomain.com/webhook` |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379` |
| `ENVIRONMENT` | Environment mode | `development` or `production` |
| `LOG_LEVEL` | Logging verbosity | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `SESSION_TIMEOUT_HOURS` | Session expiry duration | `2` |
| `MAX_RETRIES` | Max retry attempts | `3` |

## Project Structure

```
whatsapp-chatbot/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI app
│   ├── config.py                    # Settings
│   ├── database.py                  # DB setup
│   ├── models/
│   │   └── __init__.py              # SQLAlchemy models
│   ├── schemas/
│   │   ├── __init__.py              # Pydantic schemas
│   │   ├── request.py               # Request models
│   │   └── response.py              # Response models
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── webhook.py               # WhatsApp webhook routes
│   │   └── health.py                # Health check routes
│   ├── services/
│   │   ├── __init__.py
│   │   ├── whatsapp_service.py      # WhatsApp API interactions
│   │   └── conversation_service.py  # Conversation state logic
│   └── utils/
│       ├── __init__.py
│       └── logger.py                # Logging setup
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── k8s/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── configmap.yaml
│   ├── secrets.yaml
│   ├── ingress.yaml
│   └── dependencies.yaml
├── migrations/                       # Alembic migrations (future)
├── tests/                            # Unit tests (future)
├── requirements.txt
├── .env.example
├── seed_db.py                        # Database seeding script
└── README.md
```

## Security Considerations

1. **Never commit secrets**: Keep `.env` out of version control
2. **HTTPS only**: WhatsApp requires valid HTTPS certificates
3. **Webhook validation**: Always verify webhook signatures
4. **Token rotation**: Regularly rotate access tokens
5. **Rate limiting**: Implement rate limiting for production
6. **Input validation**: All user inputs are sanitized
7. **Database credentials**: Use strong passwords, rotate regularly
8. **Secrets management**: Use Kubernetes secrets or equivalent

## Performance Optimization

- **Connection pooling**: PostgreSQL pool size 20, max overflow 10
- **Async operations**: All DB operations are async for concurrency
- **Webhook processing**: Messages processed asynchronously
- **Caching**: Redis support for menu caching (optional)
- **Load balancing**: Kubernetes ingress with multiple replicas
- **Health checks**: Liveness and readiness probes for reliability

## Future Enhancements

- [ ] Message template support for cost optimization
- [ ] Rich media responses (images, documents)
- [ ] Conversation analytics dashboard
- [ ] Multi-language support
- [ ] Advanced caching strategies
- [ ] Webhook signature validation
- [ ] Rate limiting and quota management
- [ ] Admin panel for managing departments/products
- [ ] SMS fallback option
- [ ] Integration with CRM systems

## Support & Troubleshooting

For issues:
1. Check logs: `docker-compose logs -f app`
2. Review `.env` configuration
3. Verify WhatsApp API credentials
4. Test webhook with ngrok
5. Check PostgreSQL connectivity

## License

MIT License - See LICENSE file for details

## Contributors

Built for NPCI Chatbot Implementation

---

**Need help?** Check the [Troubleshooting](#troubleshooting) section or review the logs for detailed error messages.
