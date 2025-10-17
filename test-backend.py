#!/usr/bin/env python3
"""
Test script for the Music Source Separation backend
"""

import requests
import time
import os
from pathlib import Path

API_BASE = "http://localhost:8000"

def test_health():
    """Test if the backend is running"""
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code == 200:
            print("✅ Backend is running")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend. Is it running?")
        return False

def test_upload():
    """Test file upload functionality"""
    print("\n🔄 Testing file upload...")
    
    # Create a dummy audio file for testing
    test_file = "test_audio.wav"
    if not os.path.exists(test_file):
        print("⚠️  No test audio file found. Please place a test audio file named 'test_audio.wav' in the current directory.")
        return None
    
    try:
        with open(test_file, 'rb') as f:
            files = {'file': (test_file, f, 'audio/wav')}
            response = requests.post(f"{API_BASE}/upload", files=files)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Upload successful: {data}")
            return data['job_id']
        else:
            print(f"❌ Upload failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Upload error: {e}")
        return None

def test_separation(job_id):
    """Test separation process"""
    print(f"\n🔄 Testing separation for job {job_id}...")
    
    try:
        # Start separation
        response = requests.post(f"{API_BASE}/separate/{job_id}")
        if response.status_code == 200:
            print("✅ Separation started")
        else:
            print(f"❌ Separation start failed: {response.status_code}")
            return False
        
        # Poll for status
        print("🔄 Polling for status updates...")
        for i in range(30):  # Poll for up to 60 seconds
            time.sleep(2)
            status_response = requests.get(f"{API_BASE}/status/{job_id}")
            
            if status_response.status_code == 200:
                status_data = status_response.json()
                print(f"📊 Status: {status_data['status']} - Progress: {status_data['progress']}%")
                
                if status_data['status'] == 'completed':
                    print("✅ Separation completed!")
                    print(f"📁 Output files: {status_data['output_files']}")
                    return True
                elif status_data['status'] == 'error':
                    print(f"❌ Separation failed: {status_data.get('error', 'Unknown error')}")
                    return False
            else:
                print(f"❌ Status check failed: {status_response.status_code}")
                return False
        
        print("⏰ Separation timed out")
        return False
        
    except Exception as e:
        print(f"❌ Separation error: {e}")
        return False

def test_download(job_id):
    """Test file download"""
    print(f"\n🔄 Testing download for job {job_id}...")
    
    try:
        # Get job status to see available files
        status_response = requests.get(f"{API_BASE}/status/{job_id}")
        if status_response.status_code != 200:
            print("❌ Cannot get job status")
            return False
        
        status_data = status_response.json()
        if status_data['status'] != 'completed':
            print("❌ Job not completed yet")
            return False
        
        # Test downloading each stem
        for stem in status_data['output_files'].keys():
            download_url = f"{API_BASE}/download/{job_id}/{stem}"
            response = requests.get(download_url)
            
            if response.status_code == 200:
                print(f"✅ Downloaded {stem} successfully")
            else:
                print(f"❌ Download failed for {stem}: {response.status_code}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Download error: {e}")
        return False

def main():
    print("🧪 Testing Music Source Separation Backend")
    print("=" * 50)
    
    # Test 1: Health check
    if not test_health():
        print("\n❌ Backend is not running. Please start it first.")
        print("Run: python setup-backend.py (if not done)")
        print("Then: start-backend.bat (Windows) or ./start-backend.sh (Unix)")
        return
    
    # Test 2: Upload
    job_id = test_upload()
    if not job_id:
        print("\n❌ Upload test failed")
        return
    
    # Test 3: Separation
    if not test_separation(job_id):
        print("\n❌ Separation test failed")
        return
    
    # Test 4: Download
    if not test_download(job_id):
        print("\n❌ Download test failed")
        return
    
    print("\n" + "=" * 50)
    print("🎉 All tests passed! Backend is working correctly.")
    print("\nYou can now:")
    print("1. Start your frontend: npm run dev")
    print("2. Open http://localhost:5173")
    print("3. Upload and separate audio files")

if __name__ == "__main__":
    main()






