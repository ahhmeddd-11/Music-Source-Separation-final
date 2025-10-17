"""
Setup script to create the correct Google Drive folder structure
Run this in Google Colab to create the required folders
"""

from google.colab import drive
from pathlib import Path

# Mount Google Drive
drive.mount('/content/drive')

# Create the folder structure
base_path = Path('/content/drive/MyDrive/Final-Year-Project')
input_folder = base_path / 'Input_Audio'
output_folder = base_path / 'Output_Audio'

# Create directories
input_folder.mkdir(parents=True, exist_ok=True)
output_folder.mkdir(parents=True, exist_ok=True)

print("✅ Created folder structure:")
print(f"📁 Input folder: {input_folder}")
print(f"📁 Output folder: {output_folder}")

# Get folder IDs
print("\n🔗 Folder IDs for your backend configuration:")
print(f"Input folder ID: {input_folder.name}")
print(f"Output folder ID: {output_folder.name}")

# Test the paths
print(f"\n🧪 Testing paths:")
print(f"Input exists: {input_folder.exists()}")
print(f"Output exists: {output_folder.exists()}")

print("\n✅ Setup complete! Your Colab automation script should now work.")






