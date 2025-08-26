#!/usr/bin/env python3
"""
Network Device Inventory - Startup Script
"""

import os
import sys
import subprocess
import platform

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Check if requirements.txt exists
    if not os.path.exists("requirements.txt"):
        print("❌ requirements.txt not found")
        sys.exit(1)
    
    print("✅ Requirements file found")
    
    # Check if running as root/admin (for ping operations)
    if platform.system() != "Windows" and os.geteuid() != 0:
        print("⚠️  Warning: Not running as root. Ping operations may fail.")
        print("   Consider running with sudo for full functionality.")
    
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        sys.exit(1)

def create_env_file():
    """Create .env file if it doesn't exist"""
    if not os.path.exists(".env"):
        print("\n📝 Creating .env configuration file...")
        
        env_content = """DATABASE_URL=sqlite:///./network_inventory.db
SECRET_KEY=your-secret-key-change-in-production-please
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
PING_INTERVAL_MINUTES=5
"""
        
        with open(".env", "w") as f:
            f.write(env_content)
        
        print("✅ .env file created with default settings")
        print("   ⚠️  Remember to change the SECRET_KEY for production!")
    else:
        print("✅ .env file already exists")

def start_application():
    """Start the FastAPI application"""
    print("\n🚀 Starting Network Device Inventory...")
    print("   📊 Dashboard: http://localhost:8000")
    print("   📚 API Docs: http://localhost:8000/api/docs")
    print("   🔍 Alternative API Docs: http://localhost:8000/api/redoc")
    print("\n   Press Ctrl+C to stop the application")
    print("=" * 60)
    
    try:
        import uvicorn
        # Run the application
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except ImportError:
        print("❌ uvicorn not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "uvicorn"])
        import uvicorn
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n\n👋 Application stopped. Thank you for using Network Device Inventory!")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        sys.exit(1)

def main():
    """Main function"""
    print("🌐 Network Device Inventory Management System")
    print("=" * 60)
    
    try:
        check_requirements()
        install_dependencies()
        create_env_file()
        start_application()
    except KeyboardInterrupt:
        print("\n\n👋 Setup interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()