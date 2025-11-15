#!/usr/bin/env python3
"""
SmartFlow Complete Setup Script
Generates all project files and sets up the environment
"""

import os
import sys
import subprocess
from pathlib import Path

def create_directory_structure():
    """Create all necessary directories"""
    print("📁 Creating directory structure...")
    
    dirs = [
        "backend/api",
        "backend/database",
        "backend/ml",
        "backend/services",
        "desktop_app/overlay",
        "desktop_app/tray",
        "desktop_app/assets",
        "website/assets/css",
        "website/assets/js",
        "website/assets/images",
        "ml_training",
        "saved_models",
        "data/raw",
        "data/processed"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    print("✓ Directory structure created")

def setup_python_env():
    """Set up Python virtual environment"""
    print("\n🐍 Setting up Python environment...")
    
    if not Path("venv").exists():
        print("Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", "venv"])
        print("✓ Virtual environment created")
    
    # Activate instructions
    if sys.platform == "win32":
        activate_cmd = "venv\\Scripts\\activate"
    else:
        activate_cmd = "source venv/bin/activate"
    
    print(f"\n⚠️  Run: {activate_cmd}")
    print("⚠️  Then run: pip install -r backend/requirements.txt")

def setup_database():
    """Instructions for database setup"""
    print("\n🗄️  Database Setup Instructions:")
    print("="*60)
    print("1. Install PostgreSQL:")
    print("   - Windows: https://www.postgresql.org/download/windows/")
    print("   - Mac: brew install postgresql@14")
    print("   - Linux: sudo apt-get install postgresql")
    print()
    print("2. Create database:")
    print("   $ psql -U postgres")
    print("   > CREATE DATABASE smartflow_db;")
    print("   > CREATE USER smartflow WITH PASSWORD 'smartflow123';")
    print("   > GRANT ALL PRIVILEGES ON DATABASE smartflow_db TO smartflow;")
    print()
    print("3. Install Redis:")
    print("   - Windows: https://github.com/microsoftarchive/redis/releases")
    print("   - Mac: brew install redis")
    print("   - Linux: sudo apt-get install redis-server")

def setup_nodejs():
    """Instructions for Node.js setup"""
    print("\n📦 Node.js Setup Instructions:")
    print("="*60)
    print("1. Install Node.js (v18+): https://nodejs.org/")
    print()
    print("2. Install Electron dependencies:")
    print("   $ cd desktop_app")
    print("   $ npm install")
    print()
    print("3. Build desktop app:")
    print("   $ npm run build:win    # Windows")
    print("   $ npm run build:mac    # macOS")
    print("   $ npm run build:linux  # Linux")

def create_env_file():
    """Create .env file if it doesn't exist"""
    print("\n⚙️  Checking environment configuration...")
    
    if not Path(".env").exists():
        print("Creating .env file...")
        env_content = """# Database
DATABASE_URL=postgresql://smartflow:smartflow123@localhost:5432/smartflow_db

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT Secret (CHANGE THIS!)
SECRET_KEY=change-this-to-random-secret-key-use-openssl-rand-hex-32

# API Settings
API_HOST=0.0.0.0
API_PORT=8000

# ML Models
MODEL_PATH=../saved_models

# Environment
ENVIRONMENT=development
DEBUG=true
"""
        Path(".env").write_text(env_content)
        print("✓ .env file created")
        print("⚠️  IMPORTANT: Change SECRET_KEY in .env file!")
    else:
        print("✓ .env file exists")

def print_ml_training_instructions():
    """Print ML model training instructions"""
    print("\n🧠 ML Model Training:")
    print("="*60)
    print("1. Generate training data:")
    print("   $ python ml_training/generate_synthetic_data.py")
    print()
    print("2. Train content classifier (10-20 minutes):")
    print("   $ python ml_training/train_content_model.py")
    print()
    print("3. Train context detector (5-10 minutes):")
    print("   $ python ml_training/train_context_detector.py")

def print_run_instructions():
    """Print final run instructions"""
    print("\n🚀 Running SmartFlow:")
    print("="*60)
    print("1. Start backend API:")
    print("   $ cd backend")
    print("   $ python main.py")
    print()
    print("2. Start desktop app (in new terminal):")
    print("   $ cd desktop_app")
    print("   $ npm start")
    print()
    print("3. Access website:")
    print("   http://localhost:8000/")

def print_summary():
    """Print setup summary"""
    print("\n" + "="*60)
    print("✅ SETUP COMPLETE!")
    print("="*60)
    print("\n📋 Next Steps:")
    print("1. Install PostgreSQL and Redis")
    print("2. Activate virtual environment and install Python deps")
    print("3. Install Node.js dependencies")
    print("4. Train ML models")
    print("5. Start backend and desktop app")
    print()
    print("📖 See README.md for detailed instructions")
    print()
    print("Need help? Check the documentation or create an issue.")
    print("="*60)

def main():
    print("\n" + "⚡"*30)
    print("SMARTFLOW - COMPLETE SETUP")
    print("⚡"*30 + "\n")
    
    # Create directories
    create_directory_structure()
    
    # Create .env
    create_env_file()
    
    # Setup instructions
    setup_python_env()
    setup_database()
    setup_nodejs()
    print_ml_training_instructions()
    print_run_instructions()
    
    # Summary
    print_summary()

if __name__ == "__main__":
    main()