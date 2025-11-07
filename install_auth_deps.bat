#!/bin/bash
# Install authentication dependencies

echo "Installing authentication dependencies..."

pip install PyJWT==2.8.0
pip install bcrypt==4.1.2  
pip install email-validator==2.1.0
pip install passlib==1.7.4

echo "Dependencies installed successfully!"
echo "You can now run: python main.py"