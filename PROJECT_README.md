# Music Source Separation - Full Stack Application

A complete web application for music source separation using AI. The frontend is built with React/TypeScript and the backend uses FastAPI with Demucs for audio processing.

## 🎵 Features

- **Upload Audio Files**: Support for MP3, WAV, FLAC, OGG, M4A formats
- **AI-Powered Separation**: Uses Demucs htdemucs model to separate audio into 4 stems:
  - 🎤 Vocals
  - 🎸 Bass  
  - 🥁 Drums
  - 🎵 Other instruments
- **Real-time Processing**: Live progress tracking and status updates
- **Download Results**: Individual download buttons for each separated stem
- **Modern UI**: Beautiful, responsive interface with drag-and-drop upload

## 🏗️ Architecture

```
Frontend (React/TypeScript)     Backend (FastAPI/Python)
├── Upload Interface            ├── File Upload API
├── Progress Tracking          ├── Demucs Integration  
├── Download Management        ├── Background Processing
└── Modern UI Components      └── Static File Serving
```

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ and npm/yarn
- Python 3.8+
- Git

### 1. Setup Backend

```bash
# Run the setup script
python setup-backend.py

# Start the backend (Windows)
start-backend.bat

# Start the backend (Linux/Mac)
./start-backend.sh
```

The backend will be available at `http://localhost:8000`

### 2. Setup Frontend

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

### 3. Usage

1. Open `http://localhost:5173` in your browser
2. Drag and drop an audio file or click to browse
3. Click "Start Separation" to begin processing
4. Wait for the AI to separate your audio (progress shown in real-time)
5. Download individual stems (vocals, bass, drums, other)

## 📁 Project Structure

```
├── Frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── services/            # API integration
│   │   └── hooks/               # Custom React hooks
│   └── package.json
├── Backend/
│   ├── main.py                  # FastAPI application
│   ├── requirements.txt         # Python dependencies
│   └── README.md               # Backend documentation
├── setup-backend.py            # Backend setup script
├── start-backend.bat           # Windows start script
└── start-backend.sh            # Unix start script
```

## 🔧 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/upload` | Upload audio file |
| POST | `/separate/{job_id}` | Start separation process |
| GET | `/status/{job_id}` | Get job status and progress |
| GET | `/download/{job_id}/{stem}` | Download separated file |
| GET | `/jobs` | List all jobs |
| DELETE | `/jobs/{job_id}` | Delete job and files |

## 🎛️ Configuration

### Backend Configuration

The backend can be configured by modifying `backend/main.py`:

- **Model**: Change the Demucs model (default: `htdemucs`)
- **Output Format**: Configure MP3 bitrate and quality
- **CORS**: Add your frontend URLs to allowed origins

### Frontend Configuration

Create a `.env` file in the frontend root:

```env
VITE_API_URL=http://localhost:8000
```

## 🐛 Troubleshooting

### Backend Issues

1. **Model Download Fails**: The first run downloads ~1GB model. Ensure stable internet connection.
2. **CUDA Errors**: If you have GPU issues, the system will fall back to CPU processing.
3. **Port Already in Use**: Change the port in `main.py` if 8000 is occupied.

### Frontend Issues

1. **CORS Errors**: Ensure backend CORS settings include your frontend URL.
2. **API Connection**: Check that `VITE_API_URL` matches your backend URL.
3. **File Upload Fails**: Verify file size limits and supported formats.

## 📊 Performance Notes

- **Processing Time**: Depends on audio length and system performance
- **File Size**: Large files (>100MB) may take longer to process
- **Memory Usage**: Demucs requires significant RAM for processing
- **First Run**: Model download adds ~1GB to disk usage

## 🔒 Security Considerations

- File uploads are validated for type and size
- Temporary files are cleaned up after processing
- No persistent storage of user data
- CORS is configured for specific origins

## 🚀 Deployment

### Backend Deployment

1. Use a production WSGI server like Gunicorn
2. Set up proper file storage (AWS S3, etc.)
3. Configure environment variables
4. Use a reverse proxy (Nginx)

### Frontend Deployment

1. Build for production: `npm run build`
2. Deploy to static hosting (Vercel, Netlify, etc.)
3. Update API URL for production backend

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational purposes. Please respect the licenses of:
- Demucs library
- React and other frontend dependencies
- FastAPI and backend dependencies

## 🆘 Support

If you encounter issues:

1. Check the console for error messages
2. Verify all dependencies are installed
3. Ensure both frontend and backend are running
4. Check network connectivity between services

## 🎯 Future Enhancements

- [ ] User authentication and file history
- [ ] Batch processing multiple files
- [ ] Advanced audio processing options
- [ ] Real-time audio preview
- [ ] Cloud storage integration
- [ ] Mobile app version






