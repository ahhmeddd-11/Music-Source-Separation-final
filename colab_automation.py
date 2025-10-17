"""
Automated Google Colab Script for Music Separation
This script runs in Google Colab and monitors Google Drive for new files
"""

# Run this in Google Colab
import os
import time
from pathlib import Path
from google.colab import drive
from google.colab import files
import subprocess
import shutil

# Mount Google Drive
drive.mount('/content/drive')

# Configuration (same as your notebook)
model = "htdemucs"
extensions = ["mp3", "wav", "ogg", "flac"]
mp3 = True
mp3_rate = 320
float32 = False
int24 = False

# Drive paths
input_path = '/content/drive/MyDrive/Final-Year-Project/Input_Audio'
output_path = '/content/drive/MyDrive/Final-Year-Project/Output_Audio'

def find_files(in_path):
    """Find audio files in directory"""
    out = []
    for file in Path(in_path).iterdir():
        if file.suffix.lower().lstrip(".") in extensions:
            out.append(file)
    return out

def separate_file(file_path, job_id):
    """Separate a single file using Demucs"""
    print(f"Processing: {file_path}")
    
    # Create output directory for this job
    job_output_dir = Path(output_path) / job_id
    job_output_dir.mkdir(exist_ok=True)
    
    # Run Demucs separation (same command as your notebook)
    cmd = [
        "python3", "-m", "demucs.separate",
        "-o", str(job_output_dir),
        "-n", model,
        "--mp3",
        f"--mp3-bitrate={mp3_rate}",
        str(file_path)
    ]
    
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        
        if result.returncode == 0:
            print(f"Separation completed successfully for {file_path}")
            
            # Move separated files to the main output directory with job ID
            separated_dir = job_output_dir / "htdemucs" / Path(file_path).stem
            if separated_dir.exists():
                # Copy files to output directory with job ID in filename
                for stem_file in separated_dir.glob("*.mp3"):
                    new_name = f"{job_id}_{stem_file.stem}.mp3"
                    new_path = Path(output_path) / new_name
                    shutil.copy2(stem_file, new_path)
                    print(f"Saved: {new_path}")
            
            return True
        else:
            print(f"Separation failed: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"Separation timed out for {file_path}")
        return False
    except Exception as e:
        print(f"Error during separation: {e}")
        return False

def monitor_and_process():
    """Monitor input folder for new files and process them"""
    print("Starting file monitoring...")
    print(f"Watching: {input_path}")
    print(f"Output to: {output_path}")
    
    # Create directories if they don't exist
    Path(input_path).mkdir(parents=True, exist_ok=True)
    Path(output_path).mkdir(parents=True, exist_ok=True)
    print(f"✅ Created directories: {input_path} and {output_path}")
    
    processed_files = set()
    
    while True:
        try:
            # Check for new files
            if not Path(input_path).exists():
                print(f"Input directory {input_path} does not exist, creating...")
                Path(input_path).mkdir(parents=True, exist_ok=True)
                continue
            
            files = find_files(input_path)
            new_files = [f for f in files if f.name not in processed_files]
            
            if new_files:
                print(f"Found {len(new_files)} new files to process")
                
                for file_path in new_files:
                    # Extract job ID from filename (assuming format: jobid_filename.mp3)
                    filename = file_path.name
                    if '_' in filename:
                        job_id = filename.split('_')[0]
                    else:
                        job_id = f"job_{int(time.time())}"
                    
                    print(f"Processing {filename} with job ID: {job_id}")
                    
                    # Process the file
                    success = separate_file(file_path, job_id)
                    
                    if success:
                        processed_files.add(filename)
                        print(f"✅ Successfully processed {filename}")
                    else:
                        print(f"❌ Failed to process {filename}")
            
            else:
                print("No new files found, waiting...")
            
            # Wait before checking again
            time.sleep(30)  # Check every 30 seconds
            
        except KeyboardInterrupt:
            print("Monitoring stopped by user")
            break
        except Exception as e:
            print(f"Error in monitoring: {e}")
            time.sleep(10)

if __name__ == "__main__":
    # Install Demucs (same as your notebook)
    print("Installing Demucs...")
    
    # Install the custom Demucs fork
    print("Installing custom Demucs fork...")
    result = os.system("pip install -U git+https://github.com/SandhyaDevadiga/Music-Source-Separation-using-Hybrid-Demucs-master.git")
    if result != 0:
        print("❌ Failed to install custom Demucs fork")
        print("Trying standard Demucs...")
        os.system("pip install demucs")
    
    # Fix numpy version
    print("Fixing numpy version...")
    os.system("pip uninstall -y numpy")
    os.system("pip install numpy==1.26.4")
    
    # Test Demucs installation
    print("Testing Demucs installation...")
    test_result = os.system("python3 -c 'import demucs; print(\"✅ Demucs installed successfully!\")'")
    if test_result != 0:
        print("❌ Demucs installation failed, but continuing with monitoring...")
    else:
        print("✅ Demucs is ready for AI separation!")
    
    print("Starting automated music separation service...")
    monitor_and_process()
