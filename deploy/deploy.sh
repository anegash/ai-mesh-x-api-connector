#!/bin/bash
set -e

ENVIRONMENT=$1
SERVER=$2
SERVICE_NAME="x-api"
SERVICE_USER="ubuntu"
DEPLOY_TIMESTAMP=$(date +%Y%m%d_%H%M%S)

if [ -z "$ENVIRONMENT" ] || [ -z "$SERVER" ]; then
    echo "Usage: ./deploy.sh <environment> <server>"
    echo "Example: ./deploy.sh production ec2-35-173-103-83.compute-1.amazonaws.com"
    exit 1
fi

echo "🚀 Deploying $SERVICE_NAME to $ENVIRONMENT environment on $SERVER"
echo "📅 Deployment timestamp: $DEPLOY_TIMESTAMP"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to run remote commands
run_remote() {
    ssh $SERVICE_USER@$SERVER "$1"
}

# Function to copy files to remote server
copy_to_remote() {
    scp -r "$1" $SERVICE_USER@$SERVER:"$2"
}

# Test SSH connection
echo "🔍 Testing SSH connection..."
if ! ssh -o ConnectTimeout=10 $SERVICE_USER@$SERVER "echo 'SSH connection successful'"; then
    echo -e "${RED}❌ Failed to connect to $SERVER${NC}"
    exit 1
fi

# Create deployment package
echo "📦 Creating deployment package..."
TEMP_DIR=$(mktemp -d)
PACKAGE_NAME="${SERVICE_NAME}-${DEPLOY_TIMESTAMP}.tar.gz"

# Copy project files (excluding unnecessary files)
rsync -av --exclude='.git' --exclude='__pycache__' --exclude='.pytest_cache' \
    --exclude='*.pyc' --exclude='.env' --exclude='venv' \
    ./ "$TEMP_DIR/$SERVICE_NAME/"

# Create tarball
cd "$TEMP_DIR"
tar -czf "$PACKAGE_NAME" "$SERVICE_NAME"
cd - > /dev/null

echo "📤 Uploading deployment package..."
scp "$TEMP_DIR/$PACKAGE_NAME" $SERVICE_USER@$SERVER:/tmp/

# Remote deployment steps
echo "🔧 Executing remote deployment..."
run_remote "
    set -e
    
    SERVICE_DIR=\"/home/$SERVICE_USER/$SERVICE_NAME\"
    BACKUP_DIR=\"/home/$SERVICE_USER/${SERVICE_NAME}_backup_$DEPLOY_TIMESTAMP\"
    
    # Backup existing deployment if it exists
    if [ -d \"\$SERVICE_DIR\" ]; then
        echo '📋 Backing up existing deployment...'
        cp -r \"\$SERVICE_DIR\" \"\$BACKUP_DIR\"
        echo '✅ Backup created at \$BACKUP_DIR'
    fi
    
    # Extract new deployment
    echo '📂 Extracting new deployment...'
    cd /tmp
    tar -xzf \"$PACKAGE_NAME\"
    
    # Install/update deployment
    if [ -d \"\$SERVICE_DIR\" ]; then
        # Preserve .env file
        cp \"\$SERVICE_DIR/.env\" \"/tmp/$SERVICE_NAME/.env\" 2>/dev/null || true
        rm -rf \"\$SERVICE_DIR\"
    fi
    
    mv \"/tmp/$SERVICE_NAME\" \"\$SERVICE_DIR\"
    
    # Restore .env file if it was backed up
    if [ -f \"/tmp/$SERVICE_NAME/.env\" ]; then
        mv \"/tmp/$SERVICE_NAME/.env\" \"\$SERVICE_DIR/.env\"
    fi
    
    # Set permissions
    chmod +x \"\$SERVICE_DIR/deploy/\"*.sh
    
    # Install Python dependencies
    echo '📦 Installing Python dependencies...'
    cd \"\$SERVICE_DIR\"
    
    # Ensure Poetry is available
    export PATH=\"/home/$SERVICE_USER/.local/bin:\$PATH\"
    
    if ! command -v poetry &> /dev/null; then
        echo '📦 Installing Poetry...'
        curl -sSL https://install.python-poetry.org | python3.11 -
    fi
    
    # Install dependencies
    poetry install --without dev --no-interaction
    
    # Install/update systemd service
    echo '🔧 Setting up systemd service...'
    sudo cp \"\$SERVICE_DIR/deploy/$SERVICE_NAME.service\" /etc/systemd/system/
    sudo systemctl daemon-reload
    
    # Start/restart service
    if sudo systemctl is-active --quiet $SERVICE_NAME; then
        echo '🔄 Restarting service...'
        sudo systemctl restart $SERVICE_NAME
    else
        echo '▶️  Starting service...'
        sudo systemctl enable $SERVICE_NAME
        sudo systemctl start $SERVICE_NAME
    fi
    
    # Cleanup
    rm -f \"/tmp/$PACKAGE_NAME\"
    
    echo '✅ Deployment complete!'
"

# Cleanup local temp files
rm -rf "$TEMP_DIR"

# Check service status
echo "🔍 Checking service status..."
sleep 5
if run_remote "sudo systemctl is-active --quiet $SERVICE_NAME"; then
    echo -e "${GREEN}✅ Service is running successfully!${NC}"
    
    # Show service status
    echo "📊 Service status:"
    run_remote "sudo systemctl status $SERVICE_NAME --no-pager -l"
    
    echo ""
    echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
    echo ""
    echo "Service management commands:"
    echo "  Check status: ssh $SERVICE_USER@$SERVER 'sudo systemctl status $SERVICE_NAME'"
    echo "  View logs:    ssh $SERVICE_USER@$SERVER 'sudo journalctl -u $SERVICE_NAME -f'"
    echo "  Restart:      ssh $SERVICE_USER@$SERVER 'sudo systemctl restart $SERVICE_NAME'"
    echo ""
    echo "API Health Check: http://$SERVER:8000/health"
    
else
    echo -e "${RED}❌ Service failed to start!${NC}"
    echo "Checking logs..."
    run_remote "sudo journalctl -u $SERVICE_NAME --no-pager -l -n 50"
    exit 1
fi