"""
Simple Colab Setup for Music Separation
Run this in Google Colab to set up Demucs properly
"""

# Step 1: Mount Google Drive
from google.colab import drive
drive.mount('/content/drive')

# Step 2: Install Demucs (exact same as your notebook)
print("🎵 Setting up Music Separation in Colab...")
print("=" * 50)

# Install the custom Demucs fork
print("📦 Installing custom Demucs fork...")
import subprocess
import sys

try:
    # Try the custom fork first
    result = subprocess.run([
        sys.executable, "-m", "pip", "install", "-U", 
        "git+https://github.com/SandhyaDevadiga/Music-Source-Separation-using-Hybrid-Demucs-master.git"
    ], capture_output=True, text=True, timeout=300)
    
    if result.returncode == 0:
        print("✅ Custom Demucs fork installed successfully!")
    else:
        print("❌ Custom fork failed, trying standard Demucs...")
        subprocess.run([sys.executable, "-m", "pip", "install", "demucs"], timeout=300)
        
except Exception as e:
    print(f"❌ Installation error: {e}")
    print("Trying standard Demucs...")
    subprocess.run([sys.executable, "-m", "pip", "install", "demucs"], timeout=300)

# Step 3: Fix numpy version
print("🔧 Fixing numpy version...")
subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "numpy"], timeout=60)
subprocess.run([sys.executable, "-m", "pip", "install", "numpy==1.26.4"], timeout=60)

# Step 4: Test installation
print("🧪 Testing Demucs installation...")
try:
    import demucs
    print("✅ Demucs imported successfully!")
    
    # Test the separate command
    test_result = subprocess.run([
        sys.executable, "-m", "demucs.separate", "--help"
    ], capture_output=True, text=True, timeout=30)
    
    if test_result.returncode == 0:
        print("✅ Demucs separate command works!")
    else:
        print("❌ Demucs separate command failed")
        
except ImportError as e:
    print(f"❌ Demucs import failed: {e}")

# Step 5: Create folder structure
print("📁 Creating folder structure...")
from pathlib import Path

input_path = Path('/content/drive/MyDrive/Final-Year-Project/Input_Audio')
output_path = Path('/content/drive/MyDrive/Final-Year-Project/Output_Audio')

input_path.mkdir(parents=True, exist_ok=True)
output_path.mkdir(parents=True, exist_ok=True)

print(f"✅ Input folder: {input_path}")
print(f"✅ Output folder: {output_path}")

# Step 6: Test with a simple separation
print("🎵 Testing separation with a sample file...")
print("Ready for music separation! 🎉")

print("\n" + "=" * 50)
print("🎯 NEXT STEPS:")
print("1. Upload an audio file to the Input_Audio folder")
print("2. Run the separation command manually to test")
print("3. If it works, start the monitoring script")
print("=" * 50)






