const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

console.log('API_BASE_URL:', API_BASE_URL);

export interface UploadResponse {
  job_id: string;
  filename: string;
  status: string;
  message: string;
}

export interface JobStatus {
  job_id: string;
  filename: string;
  status: 'pending' | 'processing' | 'completed' | 'error';
  progress: number;
  created_at: string;
  completed_at?: string;
  error?: string;
  output_files: Record<string, string>;
}

export interface JobListResponse {
  jobs: Array<{
    job_id: string;
    filename: string;
    status: string;
    progress: number;
    created_at: string;
  }>;
}

class ApiService {
  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${API_BASE_URL}${endpoint}`;
    
    const response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  async uploadFile(file: File): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);

    console.log('Uploading file to:', `${API_BASE_URL}/upload`);
    console.log('File details:', { name: file.name, size: file.size, type: file.type });

    const response = await fetch(`${API_BASE_URL}/upload`, {
      method: 'POST',
      body: formData,
      // Don't set Content-Type header - let browser set it for FormData
    });

    console.log('Upload response status:', response.status);
    console.log('Upload response headers:', Object.fromEntries(response.headers.entries()));

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      console.error('Upload error response:', errorData);
      throw new Error(errorData.detail || `Upload failed: ${response.status}`);
    }

    const responseData = await response.json();
    console.log('Upload success response:', responseData);
    return responseData;
  }

  async startSeparation(jobId: string): Promise<{ job_id: string; status: string; message: string }> {
    return this.request(`/separate/${jobId}`, {
      method: 'POST',
    });
  }

  async getJobStatus(jobId: string): Promise<JobStatus> {
    return this.request(`/status/${jobId}`);
  }

  async listJobs(): Promise<JobListResponse> {
    return this.request('/jobs');
  }

  async deleteJob(jobId: string): Promise<{ message: string }> {
    return this.request(`/jobs/${jobId}`, {
      method: 'DELETE',
    });
  }

  getDownloadUrl(jobId: string, stem: string): string {
    return `${API_BASE_URL}/download/${jobId}/${stem}`;
  }
}

export const apiService = new ApiService();
