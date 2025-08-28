# X API Connector Deployment

Quick reference for deploying and managing the X API Connector service.

## Prerequisites

- Ubuntu EC2 instance with SSH access
- Python 3.11+ (will be installed if missing)
- Poetry (will be installed if missing)

## One-Time Server Setup

```bash
# SSH to your server and run the setup script
ssh ubuntu@your-server
git clone <your-repo>
cd x-api
./deploy/server-setup.sh
```

## Configure Environment

```bash
# Edit the .env file with actual secrets
nano /home/ubuntu/x-api/.env

# Required variables:
MESH_BEARER_SECRET=your_actual_secret_here

# Optional:
X_DEVELOPER_APP_ID=your_app_id
DEBUG=false
LOG_LEVEL=INFO
```

## Deploy Service

```bash
# From your local machine
./deploy/deploy.sh production your-server-ip

# Example:
./deploy/deploy.sh production ec2-35-173-103-83.compute-1.amazonaws.com
```

## Service Management

```bash
# Check service status
ssh ubuntu@your-server 'sudo systemctl status x-api'

# View real-time logs
ssh ubuntu@your-server 'sudo journalctl -u x-api -f'

# Restart service
ssh ubuntu@your-server 'sudo systemctl restart x-api'

# Stop service
ssh ubuntu@your-server 'sudo systemctl stop x-api'

# Start service
ssh ubuntu@your-server 'sudo systemctl start x-api'
```

## Health Check

Once deployed, test the service:
```bash
curl http://your-server:8000/health
```

## API Documentation

When `DEBUG=true`, access API docs at:
- Swagger UI: `http://your-server:8000/docs`
- ReDoc: `http://your-server:8000/redoc`

## Troubleshooting

### Service won't start
```bash
# Check systemd logs
ssh ubuntu@your-server 'sudo journalctl -u x-api --no-pager -l'

# Check configuration
ssh ubuntu@your-server 'cat /home/ubuntu/x-api/.env'
```

### Permission issues
```bash
# Fix ownership
ssh ubuntu@your-server 'sudo chown -R ubuntu:ubuntu /home/ubuntu/x-api'
```

### Log files location
- Access logs: `/var/log/x-api/access.log`
- Error logs: `/var/log/x-api/error.log`
- System logs: `journalctl -u x-api`

## Rollback

Backups are automatically created during deployment:
```bash
# List backups
ssh ubuntu@your-server 'ls -la /home/ubuntu/x-api_backup_*'

# Rollback to previous version
ssh ubuntu@your-server '
sudo systemctl stop x-api
mv /home/ubuntu/x-api /home/ubuntu/x-api_failed
mv /home/ubuntu/x-api_backup_YYYYMMDD_HHMMSS /home/ubuntu/x-api
sudo systemctl start x-api
'
```