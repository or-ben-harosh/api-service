#!/bin/bash

# Start script for API Service

echo "Starting API Service..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Run the service
echo "Running API Service on http://localhost:8080"
echo "API Documentation available at http://localhost:8080/docs"
uvicorn main:app --host 0.0.0.0 --port 8080 --reload

