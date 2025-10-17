# Music Source Separation Backend

A FastAPI backend for music source separation using Demucs. This backend provides APIs to upload audio files, separate them into individual stems (vocals, bass, drums, other), and download the results.

## Features

- Upload audio files (MP3, WAV, FLAC, OGG, M4A)
- Background processing using Demucs htdemucs model
- Real-time job status tracking
- Download separated audio files
- CORS enabled for frontend integration

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Demucs model (this will download the model on first run):
```bash
python -c "import demucs; demucs.api.list_models()"
```

## Running the Server

```bash
python main.py
```

The server will start on `http://localhost:8000`

## API Endpoints

### Upload File
- **POST** `/upload`
- Upload an audio file for separation
- Returns: `job_id`, `filename`, `status`

### Start Separation
- **POST** `/separate/{job_id}`
- Start the separation process for an uploaded file
- Returns: `job_id`, `status`, `message`

### Get Job Status
- **GET** `/status/{job_id}`
- Get the current status and progress of a job
- Returns: `job_id`, `filename`, `status`, `progress`, `output_files`

### Download Separated File
- **GET** `/download/{job_id}/{stem}`
- Download a specific separated audio file
- Available stems: `vocals`, `bass`, `drums`, `other`

### List Jobs
- **GET** `/jobs`
- List all jobs and their status

### Delete Job
- **DELETE** `/jobs/{job_id}`
- Delete a job and its associated files

## Usage Example

1. Upload a file:
```bash
curl -X POST "http://localhost:8000/upload" -F "file=@your_audio.mp3"
```

2. Start separation:
```bash
curl -X POST "http://localhost:8000/separate/{job_id}"
```

3. Check status:
```bash
curl "http://localhost:8000/status/{job_id}"
```

4. Download separated files:
```bash
curl "http://localhost:8000/download/{job_id}/vocals" -o vocals.mp3
```

## File Structure

```
backend/
├── main.py              # FastAPI application
├── requirements.txt     # Python dependencies
├── uploads/            # Uploaded files (temporary)
├── outputs/            # Demucs output files
└── static/             # Served separated files
```

## Notes

- The first run will download the Demucs model (~1GB)
- Processing time depends on audio length and system performance
- Files are automatically cleaned up when jobs are deleted
- The backend supports CORS for frontend integration

