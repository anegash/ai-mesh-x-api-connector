# X API Connector - Deployment Guide

This document provides comprehensive instructions for deploying the X API Connector microservice to production environments.

## Overview

The X API Connector is a FastAPI-based microservice that provides X (Twitter) API functionality for the AI Mesh platform. It follows the AI Mesh deployment pattern with:

- **Per-request credential handling** - User X API credentials passed via request headers/body
- **Bearer token authentication** - AI Mesh authentication via `MESH_BEARER_SECRET`
- **Systemd service management** - Auto-restart and logging
- **Poetry dependency management** - Isolated Python environment

## Architecture

### Security Model

```
User Request → AI Mesh → X API Connector → X/Twitter API
              (Bearer)   (User Creds)      (OAuth 1.0a)
```

**Server Credentials (Stored):**
- `MESH_BEARER_SECRET` - AI Mesh authentication token

**User Credentials (Per-Request):**
- `X-API-Key` - User's X API consumer key
- `X-API-Secret` - User's X API consumer secret  
- `X-Access-Token` - User's X access token
- `X-Access-Token-Secret` - User's X access token secret

### API Endpoints

| Endpoint | Method | Description | Auth Pattern |
|----------|--------|-------------|--------------|
| `/health` | GET | Health check | None |
| `/tweets` | POST | Create tweet | Request body |
| `/tweets/{tweet_id}` | GET | Get tweet | Headers |
| `/users/lookup` | POST | Lookup user | Request body |
| `/users/{user_id}` | GET | Get user by ID | Headers |
| `/users/timeline` | POST | Get user timeline | Request body |
| `/search/tweets` | GET/POST | Search tweets | Headers/Body |

## Prerequisites

### Server Requirements
- Ubuntu 20.04+ EC2 instance
- Python 3.11+
- 2GB+ RAM recommended
- Inbound access on port 8000
- SSH access with ubuntu user

### X API Access
Users must have X Developer Account with:
- API v2 access
- OAuth 1.0a credentials
- Appropriate access levels (Basic, Elevated, or Academic)

## Deployment Process

### Step 1: Server Preparation

```bash
# SSH to your server
ssh ubuntu@your-server-ip

# Clone repository (replace with actual repo)
git clone <repository-url>
cd x-api

# Run one-time server setup
./deploy/server-setup.sh
```

The setup script will:
- Install Python 3.11 and Poetry
- Create service directories
- Set up log directories
- Create `.env` template

### Step 2: Environment Configuration

```bash
# Edit environment file
nano /home/ubuntu/x-api/.env
```

**Required Configuration:**
```bash
# AI Mesh authentication (REQUIRED)
MESH_BEARER_SECRET=your_actual_mesh_bearer_secret_here

# Application settings
APP_NAME=X API Connector
DEBUG=false
LOG_LEVEL=INFO

# Optional system-level credentials
X_DEVELOPER_APP_ID=your_developer_app_id_here
```

**Important:** Set proper file permissions:
```bash
chmod 600 /home/ubuntu/x-api/.env
```

### Step 3: Deploy Service

From your local machine:

```bash
# Deploy to production
./deploy/deploy.sh production your-server-ip

# Example:
./deploy/deploy.sh production ec2-35-173-103-83.compute-1.amazonaws.com
```

The deployment script will:
1. Create deployment package
2. Upload to server  
3. Backup existing deployment
4. Install dependencies with Poetry
5. Configure systemd service
6. Start/restart service
7. Verify deployment

### Step 4: Verify Deployment

```bash
# Check service status
ssh ubuntu@your-server 'sudo systemctl status x-api'

# Test health endpoint
curl http://your-server:8000/health

# Expected response:
{
  "status": "healthy",
  "service": "X API Connector", 
  "version": "0.1.0"
}
```

## API Usage Examples

### Authentication Headers (All Requests)

```bash
# AI Mesh Bearer token
Authorization: Bearer your_mesh_bearer_secret

# User X API credentials (for header-based endpoints)
X-API-Key: user_consumer_key
X-API-Secret: user_consumer_secret  
X-Access-Token: user_access_token
X-Access-Token-Secret: user_access_token_secret
```

### Create Tweet (POST /tweets)

```bash
curl -X POST http://your-server:8000/tweets \\
  -H "Authorization: Bearer your_mesh_bearer_secret" \\
  -H "Content-Type: application/json" \\
  -d '{
    "text": "Hello from X API Connector!",
    "credentials": {
      "api_key": "user_consumer_key",
      "api_secret": "user_consumer_secret",
      "access_token": "user_access_token", 
      "access_token_secret": "user_access_token_secret"
    }
  }'
```

### Get User (GET /users/{user_id})

```bash
curl -X GET http://your-server:8000/users/12345 \\
  -H "Authorization: Bearer your_mesh_bearer_secret" \\
  -H "X-API-Key: user_consumer_key" \\
  -H "X-API-Secret: user_consumer_secret" \\
  -H "X-Access-Token: user_access_token" \\
  -H "X-Access-Token-Secret: user_access_token_secret"
```

### Search Tweets (POST /search/tweets)

```bash
curl -X POST http://your-server:8000/search/tweets \\
  -H "Authorization: Bearer your_mesh_bearer_secret" \\
  -H "Content-Type: application/json" \\
  -d '{
    "query": "python programming",
    "max_results": 10,
    "sort_order": "relevancy",
    "credentials": {
      "api_key": "user_consumer_key",
      "api_secret": "user_consumer_secret", 
      "access_token": "user_access_token",
      "access_token_secret": "user_access_token_secret"
    }
  }'
```

## Service Management

### Systemd Commands

```bash
# Check service status
sudo systemctl status x-api

# Start service
sudo systemctl start x-api

# Stop service  
sudo systemctl stop x-api

# Restart service
sudo systemctl restart x-api

# Enable auto-start on boot
sudo systemctl enable x-api

# Disable auto-start
sudo systemctl disable x-api
```

### Log Management

**View real-time logs:**
```bash
# System logs
sudo journalctl -u x-api -f

# Application logs
tail -f /var/log/x-api/access.log
tail -f /var/log/x-api/error.log
```

**Log rotation is handled automatically by systemd.**

### Performance Monitoring

```bash
# Check resource usage
ssh ubuntu@your-server 'top -p $(pgrep -f "uvicorn.*x_api")'

# Check memory usage
ssh ubuntu@your-server 'ps aux | grep x_api'

# Check disk usage
ssh ubuntu@your-server 'df -h'
```

## Troubleshooting

### Common Issues

**1. Service won't start**
```bash
# Check logs for errors
sudo journalctl -u x-api --no-pager -l

# Common causes:
# - Missing MESH_BEARER_SECRET in .env
# - Poetry not found in PATH
# - Permission issues
# - Port 8000 already in use
```

**2. Authentication failures**
```bash
# Verify .env file
cat /home/ubuntu/x-api/.env

# Check file permissions
ls -la /home/ubuntu/x-api/.env
# Should be: -rw------- ubuntu ubuntu .env
```

**3. X API errors**
```bash
# Check user credentials in requests
# Verify X API access levels
# Check rate limits in logs
```

**4. Permission denied errors**
```bash
# Fix ownership
sudo chown -R ubuntu:ubuntu /home/ubuntu/x-api
sudo chown -R ubuntu:ubuntu /var/log/x-api

# Fix permissions  
chmod 600 /home/ubuntu/x-api/.env
chmod +x /home/ubuntu/x-api/deploy/*.sh
```

### Debug Mode

Enable debug mode for detailed API documentation:

```bash
# Edit .env
DEBUG=true

# Restart service
sudo systemctl restart x-api

# Access API docs
# Swagger UI: http://your-server:8000/docs
# ReDoc: http://your-server:8000/redoc
```

**⚠️ Disable debug mode in production!**

## Rollback Procedure

Deployments automatically create backups:

```bash
# List available backups
ls -la /home/ubuntu/x-api_backup_*

# Rollback to previous version
sudo systemctl stop x-api
mv /home/ubuntu/x-api /home/ubuntu/x-api_failed_$(date +%Y%m%d_%H%M%S)
mv /home/ubuntu/x-api_backup_YYYYMMDD_HHMMSS /home/ubuntu/x-api
sudo systemctl start x-api

# Verify rollback
sudo systemctl status x-api
curl http://your-server:8000/health
```

## Security Considerations

### Server Security
- Keep system packages updated
- Use strong SSH keys (disable password auth)
- Configure firewall (allow only necessary ports)
- Regular security updates

### Application Security  
- Never store user X API credentials on server
- Rotate `MESH_BEARER_SECRET` regularly
- Monitor logs for suspicious activity
- Use HTTPS in production (behind load balancer/proxy)

### X API Security
- Users should use app-specific tokens when possible
- Implement rate limiting on client side
- Monitor for unusual API usage patterns

## Rate Limiting

The connector implements client-side rate limiting via Tweepy's built-in rate limit handling:

- Automatic backoff on rate limit hits
- Respects X API rate limit windows
- Logs rate limit events

**Rate Limits (X API v2):**
- Tweet creation: 300 tweets per 15-min window
- User lookup: 300 requests per 15-min window  
- Search: 450 requests per 15-min window

## Monitoring and Alerts

### Health Monitoring

Set up monitoring for:
- Service uptime (`/health` endpoint)
- Response times
- Error rates in logs
- Resource usage (CPU, memory, disk)

### Log Monitoring

Monitor for:
- Authentication failures
- X API rate limit hits
- Application errors
- Unusual request patterns

### Example Monitoring Script

```bash
#!/bin/bash
# Simple health check script
HEALTH_URL="http://your-server:8000/health"

if curl -f -s "$HEALTH_URL" > /dev/null; then
    echo "$(date): X API Connector is healthy"
else
    echo "$(date): X API Connector health check failed" >&2
    # Send alert (email, Slack, etc.)
fi
```

## Performance Tuning

### Uvicorn Configuration

For high-traffic deployments, consider:

```bash
# Multi-worker setup in systemd service
ExecStart=/home/ubuntu/.local/bin/poetry run uvicorn src.x_api.app:app \\
  --host 0.0.0.0 --port 8000 \\
  --workers 4 \\
  --worker-class uvicorn.workers.UvicornWorker
```

### System Tuning

```bash
# Increase file descriptor limits
echo "ubuntu soft nofile 65536" >> /etc/security/limits.conf
echo "ubuntu hard nofile 65536" >> /etc/security/limits.conf
```

## Backup Strategy

### Automated Deployment Backups
- Created automatically during each deployment
- Named with timestamp: `x-api_backup_YYYYMMDD_HHMMSS`
- Retain last 5 backups (cleanup old ones manually)

### Configuration Backup
```bash
# Backup .env file (excluding secrets for security)
cp /home/ubuntu/x-api/.env /home/ubuntu/x-api/.env.backup.$(date +%Y%m%d)
```

## Development vs Production

### Development Setup
```bash
# Local development
poetry install --with dev
make dev  # Runs with --reload

# Run tests
make test

# Format code
make format
```

### Production Differences
- `DEBUG=false` (no API docs)
- Production-grade logging
- No development dependencies
- Systemd service management
- Log rotation and monitoring

---

For additional support or questions, refer to the AI Mesh connector documentation or contact the development team.