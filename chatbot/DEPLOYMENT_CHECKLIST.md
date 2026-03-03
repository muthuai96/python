# Deployment Checklist

Complete this checklist before deploying to production.

## Pre-Deployment (Local Setup)

### 1. Environment Setup
- [ ] Python 3.11+ installed
- [ ] Virtual environment created: `python -m venv venv`
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] `.env` file created from `.env.example`

### 2. WhatsApp API Credentials
- [ ] Meta Developer Account created
- [ ] WhatsApp Business Account (WABA) created
- [ ] Phone number registered and verified
- [ ] System user created with permanent token
- [ ] Credentials captured:
  - [ ] `WHATSAPP_ACCESS_TOKEN`
  - [ ] `WHATSAPP_PHONE_NUMBER_ID`
  - [ ] `WHATSAPP_BUSINESS_ACCOUNT_ID`
  - [ ] `WEBHOOK_VERIFY_TOKEN` (custom string)

### 3. Local Testing
- [ ] `.env` filled with all credentials
- [ ] PostgreSQL available (local or docker)
- [ ] Redis available (optional but recommended)
- [ ] Database tables created (init_db works)
- [ ] Sample data seeded: `python seed_db.py`
- [ ] API runs: `python run.py` or `uvicorn app.main:app`
- [ ] Health check passes: `curl http://localhost:8000/health`
- [ ] API docs accessible: http://localhost:8000/docs

### 4. Webhook Testing (ngrok)
- [ ] ngrok installed and working
- [ ] ngrok tunnel created: `ngrok http 8000`
- [ ] Webhook URL set in Meta Dashboard
- [ ] Webhook verification token matches `.env`
- [ ] Test message sent to WhatsApp number
- [ ] Message received and processed
- [ ] Response sent back to user

### 5. Full Flow Testing
- [ ] "Hi" message → department selection works
- [ ] Department selection → product selection works
- [ ] Product selection → SPOC display works
- [ ] SPOC details display correctly
- [ ] "Hi" again → restart flow works
- [ ] Invalid selection → retry message shows
- [ ] Max retries exceeded → reset to greeting

## Docker Deployment

### 6. Docker Setup
- [ ] Dockerfile reviewed and tested
- [ ] Docker image builds: `docker build -f docker/Dockerfile -t whatsapp-chatbot:latest .`
- [ ] docker-compose.yml reviewed
- [ ] Services start: `docker-compose up -d`
- [ ] Services healthy: `docker-compose ps`
- [ ] Database initialized in container
- [ ] Logs accessible: `docker-compose logs app`

### 7. Docker Testing
- [ ] App accessible at http://localhost:8000
- [ ] Health check passes
- [ ] Webhook can receive messages
- [ ] Database operations work
- [ ] Messages sent back to WhatsApp

### 8. Image Registry
- [ ] Docker registry account ready (Docker Hub, ECR, GCR, etc.)
- [ ] Image tagged: `docker tag whatsapp-chatbot:latest <registry>/whatsapp-chatbot:v1.0.0`
- [ ] Image pushed: `docker push <registry>/whatsapp-chatbot:v1.0.0`
- [ ] Image verifiable from registry

## Kubernetes Deployment

### 9. Kubernetes Cluster
- [ ] Kubernetes cluster running (1.24+)
- [ ] kubectl configured and connected
- [ ] Persistent storage available
- [ ] Ingress controller installed (nginx recommended)
- [ ] Cert-manager installed (for HTTPS)
- [ ] Resource quotas set

### 10. Kubernetes Configuration
- [ ] k8s/secrets.yaml reviewed
  - [ ] Database credentials updated
  - [ ] WhatsApp tokens updated
  - [ ] Webhook token updated
- [ ] k8s/configmap.yaml reviewed
  - [ ] Database host updated
  - [ ] Webhook URL updated
  - [ ] Log level appropriate
- [ ] k8s/deployment.yaml reviewed
  - [ ] Image URL updated to registry URL
  - [ ] Resource limits appropriate
  - [ ] Replica count set (3 recommended)
- [ ] k8s/ingress.yaml reviewed
  - [ ] Domain updated to actual domain
  - [ ] Certificate issuer configured

### 11. Kubernetes Secrets Setup
- [ ] Create secrets: `kubectl apply -f k8s/secrets.yaml`
- [ ] Verify secrets: `kubectl get secrets app-secrets`
- [ ] Secret values are not logged anywhere

### 12. Kubernetes Deployment
- [ ] Apply ConfigMap: `kubectl apply -f k8s/configmap.yaml`
- [ ] Deploy app: `kubectl apply -f k8s/deployment.yaml`
- [ ] Create service: `kubectl apply -f k8s/service.yaml`
- [ ] Deploy ingress: `kubectl apply -f k8s/ingress.yaml`

### 13. Kubernetes Verification
- [ ] Pods running: `kubectl get pods -l app=whatsapp-chatbot`
- [ ] Services created: `kubectl get svc whatsapp-chatbot-service`
- [ ] Ingress created: `kubectl get ingress`
- [ ] Pods healthy: `kubectl describe pod <pod-name>`
- [ ] Logs accessible: `kubectl logs -f deployment/whatsapp-chatbot`
- [ ] Health check working: `curl https://yourdomain.com/health`

## Production Configuration

### 14. Security
- [ ] All secrets in environment variables (not in code)
- [ ] HTTPS enabled (cert-manager with Let's Encrypt)
- [ ] Webhook signature validation enabled
- [ ] Rate limiting configured in ingress
- [ ] Database backups configured
- [ ] Secrets rotated regularly
- [ ] Access logs enabled
- [ ] Error tracking setup (Sentry, etc.)

### 15. Monitoring & Logging
- [ ] Logging aggregation setup (ELK, Datadog, CloudWatch, etc.)
- [ ] Application metrics collection (Prometheus, etc.)
- [ ] Alerts configured for:
  - [ ] Pod restart
  - [ ] High error rate
  - [ ] Database connection issues
  - [ ] Webhook failures
  - [ ] High latency
- [ ] Dashboard created for key metrics
- [ ] On-call rotation setup

### 16. Database
- [ ] PostgreSQL cluster running
- [ ] Automatic backups configured
- [ ] Backup retention policy set
- [ ] Restore procedure tested
- [ ] Connection pooling configured
- [ ] Query optimization done
- [ ] Indexes verified
- [ ] Monitoring enabled

### 17. Performance Tuning
- [ ] Database connection pool size optimized
- [ ] Worker count appropriate for load
- [ ] Caching enabled (Redis)
- [ ] CDN enabled if serving static content
- [ ] Load testing done
- [ ] Autoscaling configured
- [ ] Capacity planned for growth

## WhatsApp Production

### 18. WhatsApp Production Mode
- [ ] Moved from sandbox to live phone number
- [ ] Phone number verified for production
- [ ] Webhook URL points to production domain (not localhost/ngrok)
- [ ] Webhook verified in Meta Dashboard for live account
- [ ] Access token refreshed (if applicable)
- [ ] Test message sent and verified

### 19. Message Templates (Optional)
- [ ] Template messages created (for cost optimization)
- [ ] Templates submitted for approval
- [ ] Approved templates documented
- [ ] Template usage integrated (if applicable)

## Post-Deployment

### 20. Testing & Validation
- [ ] Smoke test: basic flow works
- [ ] Load test: handles expected traffic
- [ ] Error test: graceful error handling
- [ ] Database test: persistence works
- [ ] Webhook test: messages received correctly
- [ ] Message test: responses sent correctly

### 21. Documentation
- [ ] Deployment guide updated
- [ ] Runbook for common issues created
- [ ] Alert procedures documented
- [ ] Rollback procedure documented
- [ ] On-call guide created
- [ ] Architecture diagram updated

### 22. Monitoring Validation
- [ ] All alerts tested
- [ ] Dashboards verified
- [ ] Log aggregation working
- [ ] Error tracking working
- [ ] Performance metrics visible

### 23. Team Handoff
- [ ] Operations team trained
- [ ] Support team briefed
- [ ] Documentation shared
- [ ] Access provisioned
- [ ] Escalation paths clear
- [ ] Support contacts listed

## Ongoing Maintenance

### 24. Regular Tasks
- [ ] Daily: Monitor logs and alerts
- [ ] Weekly: Review performance metrics
- [ ] Monthly: Database maintenance
- [ ] Monthly: Dependency updates check
- [ ] Quarterly: Security updates
- [ ] Quarterly: Disaster recovery test
- [ ] Annually: Architecture review

### 25. Update Procedure
- [ ] Version bumping strategy defined
- [ ] Rolling update procedure documented
- [ ] Rollback procedure tested
- [ ] Change log maintained
- [ ] Release notes template prepared
- [ ] Zero-downtime deployment verified

---

## Sign-Off

**Deployment Coordinator**: _________________ Date: _______

**Operations Lead**: _________________ Date: _______

**Security Review**: _________________ Date: _______

---

## Useful Commands

```bash
# Docker
docker build -f docker/Dockerfile -t whatsapp-chatbot:latest .
docker-compose up -d
docker-compose logs -f app
docker exec chatbot_app python seed_db.py

# Kubernetes
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
kubectl get pods -l app=whatsapp-chatbot
kubectl logs -f deployment/whatsapp-chatbot
kubectl scale deployment whatsapp-chatbot --replicas=5

# Health Checks
curl http://localhost:8000/health
curl http://localhost:8000/health/ready

# Database
psql -U chatbot_user -d chatbot_db
SELECT COUNT(*) FROM conversations;
SELECT COUNT(*) FROM messages;
```

---

**Status**: Ready for deployment when all checklist items are completed ✅
