#!/bin/bash
set -e

SERVICE_NAME="x-api"
SERVICE_USER="ubuntu"
SERVICE_DIR="/home/$SERVICE_USER/$SERVICE_NAME"
LOG_DIR="/var/log/$SERVICE_NAME"

echo "🔧 Setting up $SERVICE_NAME server environment..."

# Update system packages
sudo apt-get update

# Install Python 3.11 if not present
if ! command -v python3.11 &> /dev/null; then
    echo "📦 Installing Python 3.11..."
    sudo apt-get install -y software-properties-common
    sudo add-apt-repository -y ppa:deadsnakes/ppa
    sudo apt-get update
    sudo apt-get install -y python3.11 python3.11-venv python3.11-dev
fi

# Install Poetry if not present
if ! command -v poetry &> /dev/null; then
    echo "📦 Installing Poetry..."
    curl -sSL https://install.python-poetry.org | python3.11 -
    export PATH="/home/$SERVICE_USER/.local/bin:$PATH"
fi

# Create service directory
sudo mkdir -p "$SERVICE_DIR"
sudo chown -R $SERVICE_USER:$SERVICE_USER "$SERVICE_DIR"

# Create log directory
sudo mkdir -p "$LOG_DIR"
sudo chown -R $SERVICE_USER:$SERVICE_USER "$LOG_DIR"

# Create .env file if it doesn't exist
if [ ! -f "$SERVICE_DIR/.env" ]; then
    echo "📝 Creating .env file template..."
    sudo -u $SERVICE_USER cp "$SERVICE_DIR/deploy/.env.template" "$SERVICE_DIR/.env"
    sudo chmod 600 "$SERVICE_DIR/.env"
    echo "⚠️  IMPORTANT: Edit $SERVICE_DIR/.env with actual secrets before starting the service!"
    echo "   Required: MESH_BEARER_SECRET"
fi

echo "✅ Server setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit $SERVICE_DIR/.env with actual secrets"
echo "2. Run the deployment script: ./deploy/deploy.sh production <server-ip>"