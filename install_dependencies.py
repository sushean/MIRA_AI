
import subprocess
import sys
import os

def install_package(package_spec):
    """Install a package with fallback options"""
    try:
        print(f"Installing {package_spec}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_spec], 
                            capture_output=True, text=True)
        print(f"✅ Successfully installed {package_spec}")
        return True
    except subprocess.CalledProcessError as e:
        # Try without version constraint
        package_name = package_spec.split(">=")[0].split("==")[0]
        try:
            print(f"⚠️  Version constraint failed, trying latest version of {package_name}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package_name], 
                                capture_output=True, text=True)
            print(f"✅ Successfully installed {package_name} (latest version)")
            return True
        except subprocess.CalledProcessError as e2:
            print(f"❌ Failed to install {package_name}: {e2}")
            return False

def main():
    print("🤖 MIRA AI Dependency Installer")
    print("=" * 40)
    
    # Upgrade pip first
    print("Upgrading pip...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        print("✅ Pip upgraded successfully")
    except subprocess.CalledProcessError:
        print("⚠️  Could not upgrade pip, continuing with current version")
    
    print("\nInstalling dependencies...")
    
    # Core packages in order of dependency
    packages = [
        "python-dotenv>=1.0.0",
        "requests>=2.31.0", 
        "Werkzeug>=2.3.0",
        "Flask>=2.3.0",
        "eventlet>=0.33.0",
        "python-socketio>=5.9.0",
        "Flask-SocketIO>=5.3.0",
        "SpeechRecognition>=3.10.0",
        "pywin32",  # Remove version constraint for compatibility
        "openai>=1.3.0",
        "spotipy>=2.23.0",
        "winapps>=0.1.9"
    ]
    
    failed_packages = []
    
    for package in packages:
        if not install_package(package):
            failed_packages.append(package)
    
    print("\n" + "=" * 40)
    
    if not failed_packages:
        print("🎉 All dependencies installed successfully!")
        print("\nYou can now run the MIRA AI Web Platform:")
        print("   python launch_web.py")
    else:
        print(f"⚠️  {len(failed_packages)} packages failed to install:")
        for package in failed_packages:
            print(f"   - {package}")
        print("\nYou may need to install these manually:")
        for package in failed_packages:
            package_name = package.split(">=")[0].split("==")[0]
            print(f"   pip install {package_name}")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
