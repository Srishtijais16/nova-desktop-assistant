#!/bin/bash

# Jarvis Assistant - Environment Setup Script

echo "=================================="
echo "Jarvis Assistant - Setup Script"
echo "=================================="
echo ""

# Check if conda is installed
if ! command -v conda &> /dev/null; then
    echo "❌ Error: conda is not installed"
    echo "Please install Miniconda or Anaconda first"
    exit 1
fi

echo "✓ Conda found"

# Activate conda environment
echo ""
echo "Activating conda environment 'jarvis'..."

# Check if environment exists
if conda env list | grep -q "^jarvis "; then
    echo "✓ Environment 'jarvis' exists"
else
    echo "Creating conda environment 'jarvis'..."
    conda create -n jarvis python=3.10 -y
fi

# Source conda
eval "$(conda shell.bash hook)"
conda activate jarvis

echo "✓ Environment activated"

# Install Python dependencies
echo ""
echo "Installing core Python dependencies..."
cd backend
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Core dependencies installed"
else
    echo "❌ Failed to install core dependencies"
    exit 1
fi

# Ask about voice features
echo ""
echo "Do you want to install voice features (Speech-to-Text, Text-to-Speech)?"
echo "This requires system audio libraries (portaudio19-dev on Ubuntu/Debian)"
read -p "Install voice features? (y/N): " install_voice

if [[ $install_voice =~ ^[Yy]$ ]]; then
    echo ""
    echo "Installing voice dependencies..."
    pip install -r requirements-voice.txt

    if [ $? -eq 0 ]; then
        echo "✓ Voice dependencies installed"
    else
        echo "⚠️  Voice dependencies failed to install"
        echo "You may need to install system dependencies first:"
        echo "  Ubuntu/Debian: sudo apt-get install portaudio19-dev python3-pyaudio"
        echo "  Arch: sudo pacman -S portaudio"
        echo "  Fedora: sudo dnf install portaudio-devel"
        echo ""
        echo "You can install voice features later by running:"
        echo "  pip install -r backend/requirements-voice.txt"
    fi
else
    echo "⚠️  Skipping voice features (you can install later)"
fi

# Create .env file if it doesn't exist
cd ..
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    # Replace placeholder paths with actual user home directory
    sed -i "s|/home/user|$HOME|g" .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your Groq API key!"
    echo "   Get your key from: https://console.groq.com/keys"
fi

# Install frontend dependencies
echo ""
echo "Installing frontend dependencies..."
cd frontend
npm install

if [ $? -eq 0 ]; then
    echo "✓ Frontend dependencies installed"
else
    echo "❌ Failed to install frontend dependencies"
    exit 1
fi

cd ..

# Create data directories
echo ""
echo "Creating data directories..."
mkdir -p data logs models/voice_models config

echo "✓ Directories created"

# Summary
echo ""
echo "=================================="
echo "✓ Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Run the assistant with: ./scripts/run.sh"
echo "2. (Optional) Configure Gmail API credentials"
echo ""
if [[ ! $install_voice =~ ^[Yy]$ ]]; then
    echo "Note: Voice features were not installed."
    echo "To add them later, install system dependencies and run:"
    echo "  pip install -r backend/requirements-voice.txt"
    echo ""
fi
echo "For more information, see README.md"
echo ""
