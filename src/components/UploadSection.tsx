import { useState, useCallback, useEffect, useRef } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Upload, FileAudio, X, Play, Pause, CheckCircle } from "lucide-react";
import { useScrollAnimation } from "@/hooks/useScrollAnimation";
import { cn } from "@/lib/utils";
import { apiService, JobStatus } from "@/services/api";
import { AudioPlayer } from "@/components/AudioPlayer";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

interface UploadedFile {
  id: string;
  name: string;
  size: number;
  type: string;
  progress: number;
  status: 'uploading' | 'ready' | 'processing' | 'completed' | 'error';
  jobId?: string;
  originalFile?: File; // Store the original file for the player
}

export const UploadSection = () => {
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const [isDragOver, setIsDragOver] = useState(false);
  const [showCompletionDialog, setShowCompletionDialog] = useState(false);
  const [completedFileId, setCompletedFileId] = useState<string | null>(null);
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const { elementRef: titleRef, isVisible: titleVisible } = useScrollAnimation();
  const { elementRef: uploadRef, isVisible: uploadVisible } = useScrollAnimation({ threshold: 0.3 });

  // Cleanup intervals on unmount
  useEffect(() => {
    return () => {
      // Clear any running intervals
      const highestIntervalId = setTimeout(() => {}, 0) as unknown as number;
      for (let i = 0; i < highestIntervalId; i++) {
        clearInterval(i);
      }
    };
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  }, []);

  const handleDrop = useCallback(async (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    
    const droppedFiles = Array.from(e.dataTransfer.files);
    const audioFiles = droppedFiles.filter(file => 
      file.type.startsWith('audio/') || 
      ['mp3', 'wav', 'ogg', 'flac', 'm4a'].some(ext => file.name.toLowerCase().endsWith(ext))
    );

    for (const file of audioFiles) {
      const newFile: UploadedFile = {
        id: Math.random().toString(36).substr(2, 9),
        name: file.name,
        size: file.size,
        type: file.type,
        progress: 0,
        status: 'uploading',
        originalFile: file // Store the original file
      };

      setFiles(prev => [...prev, newFile]);

      try {
        // Upload file to backend
        console.log('Starting upload for file:', file.name);
        const response = await apiService.uploadFile(file);
        console.log('Upload successful, response:', response);
        
        setFiles(prev => prev.map(f => 
          f.id === newFile.id 
            ? { ...f, progress: 100, status: 'ready', jobId: response.job_id }
            : f
        ));
      } catch (error) {
        console.error('Upload failed:', error);
        setFiles(prev => prev.map(f => 
          f.id === newFile.id 
            ? { ...f, status: 'error' }
            : f
        ));
      }
    }
  }, []);

  const removeFile = (id: string) => {
    setFiles(prev => prev.filter(f => f.id !== id));
  };

  const handleFileSelect = useCallback(async (selectedFiles: FileList) => {
    const audioFiles = Array.from(selectedFiles).filter(file => 
      file.type.startsWith('audio/') || 
      ['mp3', 'wav', 'ogg', 'flac', 'm4a'].some(ext => file.name.toLowerCase().endsWith(ext))
    );

    for (const file of audioFiles) {
      const newFile: UploadedFile = {
        id: Math.random().toString(36).substr(2, 9),
        name: file.name,
        size: file.size,
        type: file.type,
        progress: 0,
        status: 'uploading',
        originalFile: file // Store the original file
      };

      setFiles(prev => [...prev, newFile]);

      try {
        // Upload file to backend
        console.log('Starting upload for file:', file.name);
        const response = await apiService.uploadFile(file);
        console.log('Upload successful, response:', response);
        
        setFiles(prev => prev.map(f => 
          f.id === newFile.id 
            ? { ...f, progress: 100, status: 'ready', jobId: response.job_id }
            : f
        ));
      } catch (error) {
        console.error('Upload failed:', error);
        setFiles(prev => prev.map(f => 
          f.id === newFile.id 
            ? { ...f, status: 'error' }
            : f
        ));
      }
    }
  }, []);

  const handleClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    fileInputRef.current?.click();
  };

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      handleFileSelect(e.target.files);
    }
  };

  const startSeparation = async (id: string) => {
    const file = files.find(f => f.id === id);
    if (!file?.jobId) return;

    setFiles(prev => prev.map(f => 
      f.id === id ? { ...f, status: 'processing', progress: 0 } : f
    ));

    try {
      // Start separation process
      await apiService.startSeparation(file.jobId);
      
      // Start 150-second progress simulation
      const startTime = Date.now();
        const totalDuration = 150000; // 150 seconds in milliseconds
      
      const progressInterval = setInterval(() => {
        const elapsed = Date.now() - startTime;
        const progress = Math.min((elapsed / totalDuration) * 100, 100);
        
        setFiles(prev => prev.map(f => {
          if (f.id === id) {
            return {
              ...f,
              progress: progress,
              status: progress >= 100 ? 'completed' : 'processing'
            };
          }
          return f;
        }));

        // When progress reaches 100%, show completion dialog
        if (progress >= 100) {
          clearInterval(progressInterval);
          
          setFiles(prev => prev.map(f => {
            if (f.id === id) {
              return {
                ...f,
                progress: 100,
                status: 'completed'
              };
            }
            return f;
          }));

          // Show completion dialog
          setCompletedFileId(id);
          setShowCompletionDialog(true);
        }
      }, 1000); // Update every second
      
    } catch (error) {
      console.error('Separation failed:', error);
      setFiles(prev => prev.map(f => 
        f.id === id ? { ...f, status: 'error' } : f
      ));
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <section className="py-20 px-6" id="upload">
      <div className="max-w-4xl mx-auto">
        <div 
          ref={titleRef}
          className={cn(
            "text-center mb-12 scroll-reveal",
            titleVisible && "visible"
          )}
        >
          <h2 className="text-4xl font-bold mb-4 bg-gradient-primary bg-clip-text text-transparent">
            Upload Your Music
          </h2>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
            Drop your audio files here and let our AI separate them into individual tracks.
            Supports MP3, WAV, FLAC, OGG, and M4A formats.
          </p>
        </div>

        <Card 
          ref={uploadRef}
          className={cn(
            "mb-8 border-primary/20 bg-card/50 backdrop-blur-sm scroll-reveal-scale hover-lift",
            uploadVisible && "visible"
          )}
        >
          <CardContent className="p-8">
            <div
              className={cn(
                "border-2 border-dashed rounded-xl p-12 text-center transition-all duration-300",
                isDragOver
                  ? "border-primary bg-primary/5 scale-105"
                  : "border-primary/30 hover:border-primary/50 hover:bg-primary/5"
              )}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
            >
              <div className="flex flex-col items-center space-y-4">
                <div className="w-16 h-16 bg-primary/10 rounded-2xl flex items-center justify-center hover-glow">
                  <Upload className="w-8 h-8 text-primary" />
                </div>
                <div>
                  <h3 className="text-xl font-semibold mb-2">Drop your audio files here</h3>
                  <p className="text-muted-foreground mb-4">
                    or click to browse and select files
                  </p>
                  <Button 
                    variant="outline" 
                    className="mx-auto hover-lift" 
                    onClick={handleClick}
                    type="button"
                  >
                    <FileAudio className="w-4 h-4 mr-2" />
                    Choose Files
                  </Button>
                </div>
                <p className="text-sm text-muted-foreground">
                  Maximum file size: 100MB • Supported formats: MP3, WAV, FLAC, OGG, M4A
                </p>
              </div>
            </div>
            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept="audio/*,.mp3,.wav,.flac,.ogg,.m4a"
              onChange={handleFileInputChange}
              className="hidden"
            />
          </CardContent>
        </Card>

        {/* File List */}
        {files.length > 0 && (
          <div className="space-y-4">
            <h3 className="text-2xl font-semibold">Uploaded Files</h3>
            {files.map((file, index) => (
              <Card 
                key={file.id} 
                className={cn(
                  "border-primary/20 bg-card/50 backdrop-blur-sm hover-lift scroll-reveal",
                  "visible",
                  `stagger-${index + 1}`
                )}
              >
                <CardContent className="p-6">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-4">
                      <div className="w-12 h-12 bg-primary/10 rounded-xl flex items-center justify-center hover-glow">
                        <FileAudio className="w-6 h-6 text-primary" />
                      </div>
                      <div>
                        <h4 className="font-medium text-lg">{file.name}</h4>
                        <p className="text-sm text-muted-foreground">{formatFileSize(file.size)}</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      {file.status === 'ready' && (
                        <Button 
                          variant="hero" 
                          size="sm"
                          className="hover-lift"
                          onClick={() => startSeparation(file.id)}
                        >
                          Start Separation
                        </Button>
                      )}
                      {file.status === 'completed' && (
                        <div className="flex items-center gap-2">
                          <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse" />
                          <span className="text-sm text-green-600 font-medium">
                            Separation Complete
                          </span>
                        </div>
                      )}
                      <Button 
                        variant="ghost" 
                        size="icon"
                        onClick={() => removeFile(file.id)}
                      >
                        <X className="w-4 h-4" />
                      </Button>
                    </div>
                  </div>

                  {/* Audio Player */}
                  {file.originalFile && (
                    <div className="mb-4">
                      <div className="text-xs text-gray-500 mb-2">
                        Debug: File stored - {file.originalFile.name} ({file.originalFile.size} bytes)
                      </div>
                      <AudioPlayer file={file.originalFile} />
                    </div>
                  )}

                  {/* Progress Bar */}
                  {(file.status === 'uploading' || file.status === 'processing') && (
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-muted-foreground">
                          {file.status === 'uploading' ? 'Uploading...' : 'Processing with AI...'}
                        </span>
                        <span className="text-primary">{Math.round(file.progress)}%</span>
                      </div>
                      <Progress value={file.progress} className="h-2" />
                      {file.status === 'processing' && (
                        <div className="text-xs text-muted-foreground text-center">
                          Estimated time remaining: {Math.max(0, Math.ceil((100 - file.progress) * 1.5))} seconds
                        </div>
                      )}
                    </div>
                  )}

                  {/* Status Indicators */}
                  <div className="flex items-center space-x-2 mt-3">
                    <div className={cn(
                      "w-3 h-3 rounded-full",
                      {
                        'bg-yellow-500 animate-pulse': file.status === 'uploading',
                        'bg-green-500': file.status === 'ready',
                        'bg-blue-500 animate-pulse': file.status === 'processing',
                        'bg-primary': file.status === 'completed',
                        'bg-red-500': file.status === 'error',
                      }
                    )} />
                    <span className="text-sm text-muted-foreground capitalize">
                      {file.status === 'ready' ? 'Ready for separation' : file.status}
                    </span>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}


        {/* Completion Dialog */}
        <Dialog open={showCompletionDialog} onOpenChange={setShowCompletionDialog}>
          <DialogContent className="sm:max-w-lg">
            {/* Larger floating bubbles */}
            <div className="absolute -top-3 -right-3 w-6 h-6 bg-primary/40 rounded-full animate-bounce"></div>
            <div className="absolute -bottom-3 -left-3 w-5 h-5 bg-primary/30 rounded-full animate-bounce delay-200"></div>
            <div className="absolute top-2 -left-4 w-4 h-4 bg-primary/20 rounded-full animate-bounce delay-400"></div>
            <div className="absolute -top-2 -right-4 w-5 h-5 bg-primary/35 rounded-full animate-bounce delay-600"></div>
            <div className="absolute top-4 -right-6 w-3 h-3 bg-primary/25 rounded-full animate-bounce delay-300"></div>
            <div className="absolute -bottom-4 -right-5 w-4 h-4 bg-primary/30 rounded-full animate-bounce delay-500"></div>
            <div className="absolute top-6 -left-6 w-3.5 h-3.5 bg-primary/35 rounded-full animate-bounce delay-700"></div>
            <div className="absolute -top-4 left-2 w-4.5 h-4.5 bg-primary/40 rounded-full animate-bounce delay-100"></div>
            
            <DialogHeader className="text-center pb-4">
              <div className="mx-auto mb-4 w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center">
                <CheckCircle className="h-10 w-10 text-primary animate-bounce" />
              </div>
              <DialogTitle className="text-2xl font-bold text-foreground">
                🎉 Separation Complete!
              </DialogTitle>
              <DialogDescription className="text-lg text-muted-foreground mt-2">
                Your audio has been successfully separated using AI technology
              </DialogDescription>
            </DialogHeader>
            
            <div className="py-6">
              <div className="bg-gradient-to-br from-primary/10 to-primary/5 border border-primary/20 rounded-xl p-6 shadow-lg">
                <div className="text-center">
                  <div className="flex items-center justify-center gap-3 text-primary mb-4">
                    <CheckCircle className="h-6 w-6" />
                    <span className="text-xl font-semibold">Successfully Processed!</span>
                  </div>
                  
                  <div className="space-y-3 text-muted-foreground">
                    <p className="text-base">
                      Your separated tracks have been stored in your Google Drive folder and are ready for use.
                    </p>
                    
                    <div className="bg-card/50 border border-primary/10 rounded-lg p-4 mt-4">
                      <div className="flex items-center justify-center gap-2 text-sm font-medium text-muted-foreground mb-2">
                        <span className="w-2 h-2 bg-primary rounded-full animate-pulse"></span>
                        Processing Summary
                      </div>
                      <div className="grid grid-cols-2 gap-3 text-sm">
                        <div className="text-center">
                          <div className="font-semibold text-foreground text-lg">4 Tracks</div>
                          <div className="text-muted-foreground">Generated</div>
                        </div>
                        <div className="text-center">
                          <div className="font-semibold text-foreground text-lg">AI Powered</div>
                          <div className="text-muted-foreground">Separation</div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div className="flex justify-center pt-2">
              <Button 
                onClick={() => setShowCompletionDialog(false)}
                className="bg-primary hover:bg-primary/90 text-primary-foreground font-semibold px-8 py-3 rounded-lg shadow-lg hover:shadow-xl transition-all duration-200 transform hover:scale-105"
              >
                <CheckCircle className="h-5 w-5 mr-2" />
                Awesome! Got it
              </Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>
    </section>
  );
};