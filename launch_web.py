
import sys
import os
import subprocess
import webbrowser
import time
from threading import Timer

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        'flask',
        'flask-socketio',
        'spotipy',
        'python-dotenv', 
        'speechrecognition',
        'pywin32',
        'requests',
        'openai',
        'winapps',
        'eventlet'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'python-dotenv':
                import dotenv
            elif package == 'speechrecognition':
                import speech_recognition
            elif package == 'pywin32':
                import win32com.client
            elif package == 'flask-socketio':
                import flask_socketio
            else:
                __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies():
    """Install missing dependencies"""
    print("Installing required packages...")
    try:
        # First, upgrade pip
        print("Upgrading pip...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        
        # Install packages individually to handle version conflicts better
        packages = [
            "Flask>=2.3.0",
            "Flask-SocketIO>=5.3.0", 
            "SpeechRecognition>=3.10.0",
            "pywin32>=307",
            "requests>=2.31.0",
            "openai>=1.3.0",
            "spotipy>=2.23.0",
            "python-dotenv>=1.0.0",
            "winapps>=0.1.9",
            "eventlet>=0.33.0",
            "python-socketio>=5.9.0",
            "Werkzeug>=2.3.0"
        ]
        
        for package in packages:
            print(f"Installing {package}...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            except subprocess.CalledProcessError as e:
                print(f"Warning: Could not install {package}, trying without version constraint...")
                package_name = package.split(">=")[0].split("==")[0]
                subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
        
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        print("Try installing manually: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists and has required variables"""
    if not os.path.exists('.env'):
        print("⚠️  Warning: .env file not found!")
        print("Creating a sample .env file...")
        
        sample_env = """# OpenAI API
API_OPENAI=your_openai_api_key_here

# Spotify API
SPOTIPY_CLIENT_ID=your_spotify_client_id_here
SPOTIPY_CLIENT_SECRET=your_spotify_client_secret_here
SPOTIPY_REDIRECT_URI=http://localhost:8080

# RapidAPI (for weather and web search)
RAPIDAPI_KEY=your_rapidapi_key_here
RAPIDAPI_HOST=ai-weather-by-meteosource.p.rapidapi.com
"""
        
        with open('.env', 'w') as f:
            f.write(sample_env)
        
        print("📝 Sample .env file created. Please add your API keys before running the app.")
        return False
    
    return True

def open_browser():
    """Open the web browser after a delay"""
    time.sleep(3)  # Wait for the server to start
    webbrowser.open('http://localhost:5000')

def main():
    """Main launcher function"""
    print("🤖 MIRA AI Web Platform Launcher")
    print("=" * 50)
    print("Developed by Sushean Sharma")
    print("Modern web interface for MIRA AI Voice Assistant")
    print()
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    missing = check_dependencies()
    
    if missing:
        print("❌ Missing required packages:")
        for package in missing:
            print(f"   - {package}")
        print()
        
        response = input("Install missing packages automatically? (y/n): ").lower().strip()
        if response == 'y':
            if not install_dependencies():
                input("Press Enter to exit...")
                return
        else:
            print("Please install missing packages manually:")
            print(f"pip install {' '.join(missing)}")
            input("Press Enter to exit...")
            return
    else:
        print("✅ All dependencies satisfied!")
    
    # Check environment file
    print("🔧 Checking environment configuration...")
    if not check_env_file():
        input("Press Enter to exit...")
        return
    
    print("✅ Environment configuration found!")
    print()
    
    # Check if app.py exists
    if not os.path.exists('app.py'):
        print("❌ Error: app.py not found!")
        print("Make sure you're running this from the correct directory.")
        input("Press Enter to exit...")
        return
    
    print("🚀 Starting MIRA AI Web Platform...")
    print("🌐 The web interface will open automatically in your browser")
    print("📍 URL: http://localhost:5000")
    print()
    print("Features available:")
    print("  • 🎤 Voice recognition and control")
    print("  • 💬 Interactive chat interface")
    print("  • 🎵 Spotify integration")
    print("  • 🌤️  Weather information")
    print("  • 🔍 Web search")
    print("  • 🚀 Quick app launcher")
    print("  • ⚙️  Advanced control panel")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Schedule browser opening
    Timer(3.0, open_browser).start()
    
    try:
        # Import and run the Flask app
        os.environ['FLASK_ENV'] = 'development'
        from app import app, socketio
        
        # Run the Flask-SocketIO app
        socketio.run(app, debug=False, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)
        
    except ImportError as e:
        print(f"❌ Error importing app module: {e}")
        print("Make sure app.py is in the same directory and all dependencies are installed.")
        input("Press Enter to exit...")
        
    except KeyboardInterrupt:
        print("\n🛑 Shutting down MIRA AI Web Platform...")
        print("👋 Goodbye!")
        
    except Exception as e:
        print(f"❌ Error starting web platform: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()
