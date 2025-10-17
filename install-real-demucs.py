#!/usr/bin/env python3
"""
Install the exact same Demucs setup as your Colab notebook
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def main():
    print("🎵 Setting up Real Music Separation (Same as Colab)")
    print("=" * 60)
    
    # Check if we're in the backend directory
    if not os.path.exists("backend"):
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Change to backend directory
    os.chdir("backend")
    
    print("📦 Installing the exact same Demucs fork from your Colab notebook...")
    
    # Step 1: Install the custom Demucs fork (same as Colab Cell 0)
    if not run_command(
        "pip install -U git+https://github.com/SandhyaDevadiga/Music-Source-Separation-using-Hybrid-Demucs-master.git",
        "Installing custom Demucs fork"
    ):
        print("❌ Failed to install custom Demucs fork")
        print("💡 Make sure Git is installed on your system")
        print("   Download from: https://git-scm.com/download/win")
        sys.exit(1)
    
    # Step 2: Fix numpy version (same as Colab Cell 1)
    print("\n🔧 Fixing numpy version...")
    run_command("pip uninstall -y numpy", "Uninstalling current numpy")
    run_command("pip install numpy==1.26.4", "Installing numpy 1.26.4")
    
    # Step 3: Test Demucs installation
    print("\n🧪 Testing Demucs installation...")
    if run_command("python -c \"import demucs; print('Demucs installed successfully')\"", "Testing Demucs import"):
        print("\n🎉 SUCCESS! Real AI separation is now available!")
        print("\nYour backend will now use the same Demucs as your Colab notebook")
        print("Features:")
        print("  ✅ Real AI-powered music separation")
        print("  ✅ 4 stems: vocals, bass, drums, other")
        print("  ✅ MP3 output at 320 kbps")
        print("  ✅ Same quality as Google Colab")
    else:
        print("❌ Demucs installation failed")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🚀 Setup completed! Your music separation app now has real AI!")
    print("\nTo start the backend:")
    print("  cd backend")
    print("  python main.py")

if __name__ == "__main__":
    main()






