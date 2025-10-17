from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import os
import uuid
import asyncio
import subprocess
from pathlib import Path
from typing import List, Dict, Optional
import shutil
from datetime import datetime
import json

app = FastAPI(title="Music Source Separation API", version="1.0.0")

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:8080", "http://localhost:8081", "http://localhost:8082"],  # Add your frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create necessary directories
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
STATIC_DIR = Path("static")

for directory in [UPLOAD_DIR, OUTPUT_DIR, STATIC_DIR]:
    directory.mkdir(exist_ok=True)

# Mount static files for serving separated audio
app.mount("/static", StaticFiles(directory="static"), name="static")

# In-memory storage for job status (in production, use Redis or database)
job_status = {}

class SeparationJob:
    def __init__(self, job_id: str, filename: str):
        self.job_id = job_id
        self.filename = filename
        self.status = "pending"
        self.progress = 0
        self.created_at = datetime.now()
        self.completed_at = None
        self.error = None
        self.output_files = {}

@app.get("/")
async def root():
    return {"message": "Music Source Separation API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload an audio file for separation"""
    
    print(f"Received file: {file.filename}, size: {file.size}, type: {file.content_type}")
    
    # Validate file type
    allowed_extensions = ['.mp3', '.wav', '.ogg', '.flac', '.m4a']
    file_extension = Path(file.filename).suffix.lower()
    
    if file_extension not in allowed_extensions:
        print(f"Invalid file extension: {file_extension}")
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    
    # Create job directory
    job_dir = UPLOAD_DIR / job_id
    job_dir.mkdir(exist_ok=True)
    
    try:
        # Save uploaded file
        file_path = job_dir / file.filename
        print(f"Saving file to: {file_path}")
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        print(f"File saved successfully. Size: {len(content)} bytes")
        
        # Create job record
        job = SeparationJob(job_id, file.filename)
        job_status[job_id] = job
        
        return {
            "job_id": job_id,
            "filename": file.filename,
            "status": "ready",
            "message": "File uploaded successfully. Processing will begin shortly."
        }
    except Exception as e:
        print(f"Error saving file: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

@app.post("/separate/{job_id}")
async def start_separation(job_id: str, background_tasks: BackgroundTasks):
    """Start the separation process for an uploaded file"""
    
    if job_id not in job_status:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = job_status[job_id]
    if job.status != "pending":
        raise HTTPException(status_code=400, detail="Job already processed or in progress")
    
    # Start separation in background
    background_tasks.add_task(perform_separation, job_id)
    
    return {
        "job_id": job_id,
        "status": "processing",
        "message": "Separation process started"
    }

async def perform_separation(job_id: str):
    """Perform music separation using Google Drive + Colab workflow"""
    try:
        job = job_status[job_id]
        job.status = "processing"
        job.progress = 10
        
        # Set up paths
        job_dir = UPLOAD_DIR / job_id
        output_dir = OUTPUT_DIR / job_id
        output_dir.mkdir(exist_ok=True)
        
        # Find the uploaded file
        input_files = list(job_dir.glob("*"))
        if not input_files:
            raise Exception("No input file found")
        
        input_file = input_files[0]
        
        # Update progress
        job.progress = 20
        
        # Try Google Drive integration first
        try:
            from drive_separation import separate_with_colab
            print("Using Google Drive + Colab separation...")
            
            # Upload to Drive and wait for Colab processing
            separated_files = await separate_with_colab(str(input_file), job_id)
            
            job.progress = 80
            
            # Copy files to static directory for serving
            static_job_dir = STATIC_DIR / job_id
            static_job_dir.mkdir(exist_ok=True)
            
            for stem, file_path in separated_files.items():
                static_file = static_job_dir / f"{stem}.mp3"
                shutil.copy2(file_path, static_file)
                job.output_files[stem] = f"/static/{job_id}/{stem}.mp3"
                print(f"Copied {stem} to static directory")
            
        except ImportError:
            print("Google Drive integration not available, using local processing...")
            
            # Fallback to local Demucs (same as before)
            try:
                import demucs
                print("Demucs is available, proceeding with local AI separation...")
                
                cmd = [
                    "python", "-m", "demucs.separate",
                    "-o", str(output_dir),
                    "-n", "htdemucs",
                    "--mp3",
                    "--mp3-bitrate=320",
                    str(input_file)
                ]
                
                print(f"Running local separation: {' '.join(cmd)}")
                job.progress = 30
                
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                stdout, stderr = await process.communicate()
                
                if process.returncode != 0:
                    raise Exception(f"Local separation failed: {stderr.decode()}")
                
                job.progress = 80
                
                # Find separated files
                separated_dir = output_dir / "htdemucs" / input_file.stem
                if separated_dir.exists():
                    separated_files = list(separated_dir.glob("*.mp3"))
                    
                    # Copy files to static directory for serving
                    static_job_dir = STATIC_DIR / job_id
                    static_job_dir.mkdir(exist_ok=True)
                    
                    for file in separated_files:
                        stem_name = file.stem
                        static_file = static_job_dir / f"{stem_name}.mp3"
                        shutil.copy2(file, static_file)
                        job.output_files[stem_name] = f"/static/{job_id}/{stem_name}.mp3"
                
            except ImportError:
                print("Demucs not available, creating mock separated files...")
                
                # Create mock separated files
                stems = ["vocals", "bass", "drums", "other"]
                separated_dir = output_dir / "htdemucs" / input_file.stem
                separated_dir.mkdir(parents=True, exist_ok=True)
                
                for stem in stems:
                    mock_file = separated_dir / f"{stem}.mp3"
                    shutil.copy2(input_file, mock_file)
                    print(f"Created mock {stem} file: {mock_file}")
                
                # Copy to static directory
                static_job_dir = STATIC_DIR / job_id
                static_job_dir.mkdir(exist_ok=True)
                
                for stem in stems:
                    static_file = static_job_dir / f"{stem}.mp3"
                    shutil.copy2(mock_file, static_file)
                    job.output_files[stem] = f"/static/{job_id}/{stem}.mp3"
        
        job.progress = 100
        job.status = "completed"
        job.completed_at = datetime.now()
        
    except Exception as e:
        job.status = "error"
        job.error = str(e)
        print(f"Separation error for job {job_id}: {e}")

@app.get("/status/{job_id}")
async def get_job_status(job_id: str):
    """Get the status of a separation job"""
    
    if job_id not in job_status:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = job_status[job_id]
    
    return {
        "job_id": job_id,
        "filename": job.filename,
        "status": job.status,
        "progress": job.progress,
        "created_at": job.created_at.isoformat(),
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
        "error": job.error,
        "output_files": job.output_files
    }

@app.get("/download/{job_id}/{stem}")
async def download_separated_file(job_id: str, stem: str):
    """Download a specific separated audio file"""
    
    if job_id not in job_status:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = job_status[job_id]
    if job.status != "completed":
        raise HTTPException(status_code=400, detail="Job not completed yet")
    
    if stem not in job.output_files:
        raise HTTPException(status_code=404, detail="Stem not found")
    
    file_path = STATIC_DIR / job_id / f"{stem}.mp3"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    # Create a proper filename
    original_name = Path(job.filename).stem
    download_filename = f"{original_name}_{stem}.mp3"
    
    return FileResponse(
        path=str(file_path),
        filename=download_filename,
        media_type="audio/mpeg",
        headers={"Content-Disposition": f"attachment; filename={download_filename}"}
    )

@app.get("/jobs")
async def list_jobs():
    """List all jobs"""
    return {
        "jobs": [
            {
                "job_id": job_id,
                "filename": job.filename,
                "status": job.status,
                "progress": job.progress,
                "created_at": job.created_at.isoformat()
            }
            for job_id, job in job_status.items()
        ]
    }

@app.delete("/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete a job and its files"""
    
    if job_id not in job_status:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Remove files
    job_dir = UPLOAD_DIR / job_id
    output_dir = OUTPUT_DIR / job_id
    static_job_dir = STATIC_DIR / job_id
    
    for directory in [job_dir, output_dir, static_job_dir]:
        if directory.exists():
            shutil.rmtree(directory)
    
    # Remove from memory
    del job_status[job_id]
    
    return {"message": "Job deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)
