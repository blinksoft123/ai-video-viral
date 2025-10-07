#!/bin/bash

# Viral AI Video Automation System - Setup Script
# This script sets up the development environment

echo "🚀 Setting up Viral AI Video Automation System"
echo "=============================================="

# Check Python version
echo "📋 Checking Python version..."
python3 --version

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Create virtual environment
echo "🐍 Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "⚡ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create storage directories
echo "📁 Creating storage directories..."
mkdir -p storage/{scripts,voice,videos,thumbnails,temp}
mkdir -p logs

# Copy configuration template
echo "⚙️ Setting up configuration..."
if [ ! -f "config/config.yaml" ]; then
    cp config/config.example.yaml config/config.yaml
    echo "✅ Configuration template copied to config/config.yaml"
    echo "📝 Please edit config/config.yaml and add your API keys"
else
    echo "ℹ️ Configuration file already exists"
fi

# Initialize database (placeholder for future)
echo "🗄️ Database setup..."
echo "ℹ️ Database initialization will be added in future updates"

# Set up Git hooks (optional)
if [ -d ".git" ]; then
    echo "🔧 Setting up Git hooks..."
    # Future: Add pre-commit hooks for code formatting
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "🎬 Next steps:"
echo "1. Edit config/config.yaml and add your API keys:"
echo "   - OpenAI API key (for GPT-4)"
echo "   - Anthropic API key (for Claude)"
echo "   - ElevenLabs API key (for voice generation)"
echo "   - Synthesia API key (for video generation)"
echo "   - YouTube OAuth credentials"
echo ""
echo "2. Test the system:"
echo "   python src/main.py --topic 'Your First Viral Video Test'"
echo ""
echo "3. Create your first viral video:"
echo "   python src/main.py --topic 'AI Revolution 2024' --save-results"
echo ""
echo "📚 Read README.md for detailed usage instructions"
echo "🐛 Report issues on GitHub: [your-github-repo]"
echo ""
echo "🚀 Happy viral video creating!"