#!/bin/bash
echo "Starting Music Source Separation Backend..."
cd backend
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run setup-backend.py first."
    exit 1
fi
source venv/bin/activate
python main.py

