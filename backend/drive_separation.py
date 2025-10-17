"""
Google Drive-based Music Separation Service
Integrates with your existing Colab notebook workflow
"""

import os
import time
import json
from pathlib import Path
from datetime import datetime
import asyncio
from typing import Dict, List, Optional

# Google Drive API imports
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
    import io
    DRIVE_AVAILABLE = True
except ImportError:
    DRIVE_AVAILABLE = False
    print("Google Drive API not available. Install with: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")

class DriveSeparationService:
    def __init__(self):
        self.service = None
        self.credentials = None
        self.SCOPES = ['https://www.googleapis.com/auth/drive']
        self.CREDENTIALS_FILE = 'credentials.json'
        self.TOKEN_FILE = 'token.json'
        
        # Drive folder IDs (you'll need to set these)
        self.INPUT_FOLDER_ID = "1F8fOIo5NHuzX-4G5DUsSjQJB4IUg2UIf"  # Set your input folder ID
        self.OUTPUT_FOLDER_ID ="1g0_haC6wXId16p3EazLSlemfiaYky_6v"  # Set your output folder ID
        
    async def authenticate(self):
        """Authenticate with Google Drive API"""
        if not DRIVE_AVAILABLE:
            raise Exception("Google Drive API not available")
            
        creds = None
        if os.path.exists(self.TOKEN_FILE):
            creds = Credentials.from_authorized_user_file(self.TOKEN_FILE, self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.CREDENTIALS_FILE, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open(self.TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
        
        self.credentials = creds
        self.service = build('drive', 'v3', credentials=creds)
        return True
    
    async def upload_to_drive(self, file_path: str, folder_id: str = None) -> str:
        """Upload file to Google Drive"""
        if not self.service:
            await self.authenticate()
        
        folder_id = folder_id or self.INPUT_FOLDER_ID
        if not folder_id:
            raise Exception("No folder ID specified")
        
        file_metadata = {
            'name': Path(file_path).name,
            'parents': [folder_id]
        }
        
        media = MediaFileUpload(file_path, resumable=True)
        file = self.service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id'
        ).execute()
        
        return file.get('id')
    
    async def download_from_drive(self, file_id: str, local_path: str):
        """Download file from Google Drive"""
        if not self.service:
            await self.authenticate()
        
        request = self.service.files().get_media(fileId=file_id)
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        
        done = False
        while done is False:
            status, done = downloader.next_chunk()
        
        with open(local_path, 'wb') as f:
            f.write(fh.getvalue())
    
    async def list_files_in_folder(self, folder_id: str) -> List[Dict]:
        """List files in a Google Drive folder"""
        if not self.service:
            await self.authenticate()
        
        results = self.service.files().list(
            q=f"'{folder_id}' in parents",
            fields="files(id, name, createdTime)"
        ).execute()
        
        return results.get('files', [])
    
    async def wait_for_separation_completion(self, job_id: str, timeout: int = 300) -> bool:
        """Wait for Colab to complete separation and upload results"""
        print(f"Waiting for separation completion for job {job_id}...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                # Check if output files exist in the output folder
                output_files = await self.list_files_in_folder(self.OUTPUT_FOLDER_ID)
                
                # Look for files with our job ID
                job_files = [f for f in output_files if job_id in f['name']]
                
                if len(job_files) >= 4:  # We expect 4 stems
                    print(f"Found {len(job_files)} output files for job {job_id}")
                    return True
                
                print(f"Waiting... Found {len(job_files)} files so far")
                await asyncio.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                print(f"Error checking for completion: {e}")
                await asyncio.sleep(10)
        
        print(f"Timeout waiting for separation completion for job {job_id}")
        return False
    
    async def download_separated_files(self, job_id: str, local_output_dir: str) -> Dict[str, str]:
        """Download separated files from Google Drive"""
        if not self.service:
            await self.authenticate()
        
        # List files in output folder
        output_files = await self.list_files_in_folder(self.OUTPUT_FOLDER_ID)
        job_files = [f for f in output_files if job_id in f['name']]
        
        separated_files = {}
        stems = ['vocals', 'bass', 'drums', 'other']
        
        for stem in stems:
            # Find the file for this stem
            stem_file = None
            for file in job_files:
                if stem in file['name'].lower():
                    stem_file = file
                    break
            
            if stem_file:
                local_path = Path(local_output_dir) / f"{stem}.mp3"
                await self.download_from_drive(stem_file['id'], str(local_path))
                separated_files[stem] = str(local_path)
                print(f"Downloaded {stem}: {local_path}")
        
        return separated_files

# Global service instance
drive_service = DriveSeparationService()

async def separate_with_colab(file_path: str, job_id: str) -> Dict[str, str]:
    """
    Complete workflow:
    1. Upload file to Google Drive input folder
    2. Wait for Colab to process it
    3. Download separated files from output folder
    """
    try:
        # Step 1: Upload input file to Drive
        print(f"Uploading {file_path} to Google Drive...")
        file_id = await drive_service.upload_to_drive(file_path)
        print(f"Uploaded file ID: {file_id}")
        
        # Step 2: Wait for Colab processing
        print("Waiting for Colab to process the file...")
        success = await drive_service.wait_for_separation_completion(job_id)
        
        if not success:
            raise Exception("Separation timed out")
        
        # Step 3: Download separated files
        print("Downloading separated files...")
        output_dir = Path("outputs") / job_id / "htdemucs" / Path(file_path).stem
        output_dir.mkdir(parents=True, exist_ok=True)
        
        separated_files = await drive_service.download_separated_files(job_id, str(output_dir))
        
        return separated_files
        
    except Exception as e:
        print(f"Drive separation failed: {e}")
        raise e
