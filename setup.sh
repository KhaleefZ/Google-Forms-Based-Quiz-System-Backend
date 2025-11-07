#!/bin/bash

echo "Setting up Google Quiz Backend..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed or not in PATH"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create credentials directory
if [ ! -d "credentials" ]; then
    echo "Creating credentials directory..."
    mkdir credentials
fi

# Create sample service account file
if [ ! -f "credentials/service-account.json" ]; then
    echo "Creating sample service account file..."
    cat > credentials/service-account.json << EOF
{
  "type": "service_account",
  "project_id": "your-project-id",
  "private_key_id": "your-private-key-id",
  "private_key": "your-private-key",
  "client_email": "your-service-account-email",
  "client_id": "your-client-id",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token"
}
EOF
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo ".env file not found! Please create it from the template."
    echo "Required environment variables:"
    echo "- MONGODB_URI"
    echo "- GOOGLE_CLIENT_ID"
    echo "- GOOGLE_CLIENT_SECRET"
    echo "- SMTP credentials"
    exit 1
fi

echo
echo "Setup completed successfully!"
echo
echo "Next steps:"
echo "1. Update the .env file with your actual credentials"
echo "2. Replace credentials/service-account.json with your actual Google service account key"
echo "3. Run './run.sh' to start the server"
echo