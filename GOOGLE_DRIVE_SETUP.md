# Google Drive + Colab Integration Setup

This guide will help you set up the Google Drive integration for your music separation app.

## 🎯 **How It Works:**

1. **Frontend** → Upload file to backend
2. **Backend** → Upload file to Google Drive
3. **Google Colab** → Monitor Drive, process with AI, save results
4. **Backend** → Download results from Drive
5. **Frontend** → Download separated files

## 📋 **Setup Steps:**

### **Step 1: Google Drive API Setup**

1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Create a new project** or select existing one
3. **Enable Google Drive API**:
   - Go to "APIs & Services" → "Library"
   - Search for "Google Drive API"
   - Click "Enable"

4. **Create credentials**:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Choose "Desktop application"
   - Download the JSON file as `credentials.json`
   - Place it in your `backend/` folder

### **Step 2: Google Drive Folder Setup**

1. **Create folders in Google Drive**:
   - `FinalYearProject/Input_Audio` (for input files)
   - `FinalYearProject/Output_Audio` (for output files)

2. **Get folder IDs**:
   - Open each folder in Google Drive
   - Copy the folder ID from the URL
   - Update `backend/drive_separation.py`:
     ```python
     self.INPUT_FOLDER_ID = "your_input_folder_id_here"
     self.OUTPUT_FOLDER_ID = "your_output_folder_id_here"
     ```

### **Step 3: Install Google Drive Dependencies**

```bash
cd backend
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### **Step 4: Set Up Google Colab Automation**

1. **Open Google Colab**: https://colab.research.google.com/
2. **Upload the automation script**:
   - Copy the contents of `colab_automation.py`
   - Paste into a new Colab notebook
   - Run the cell

3. **The Colab will**:
   - Install Demucs (same as your notebook)
   - Monitor your Google Drive for new files
   - Process files automatically
   - Save results back to Drive

### **Step 5: Test the Integration**

1. **Start your backend**:
   ```bash
   cd backend
   python main.py
   ```

2. **Start your frontend**:
   ```bash
   npm run dev
   ```

3. **Upload a file** in your frontend
4. **Watch the magic happen**:
   - File uploads to Google Drive
   - Colab processes it with AI
   - Results download automatically
   - You get real AI separation!

## 🔧 **Configuration:**

### **Backend Configuration**
Update `backend/drive_separation.py`:
```python
self.INPUT_FOLDER_ID = "your_input_folder_id"
self.OUTPUT_FOLDER_ID = "your_output_folder_id"
```

### **Colab Configuration**
The Colab script will automatically:
- Use the same Demucs setup as your notebook
- Monitor the input folder
- Process files with job IDs
- Save results with job IDs

## 🎵 **Benefits:**

- ✅ **Real AI separation** (same quality as your Colab)
- ✅ **No local Demucs installation** needed
- ✅ **Scalable** - can handle multiple users
- ✅ **Same model** as your notebook
- ✅ **Automatic processing**

## 🚀 **Usage:**

1. Upload file in frontend
2. Backend uploads to Google Drive
3. Colab automatically processes it
4. Results appear in your frontend
5. Download real AI-separated files!

## 🔍 **Monitoring:**

- **Backend logs**: Show upload/download progress
- **Colab logs**: Show AI processing progress
- **Google Drive**: See files being processed

Your music separation app now has the **exact same AI capabilities** as your Colab notebook, but through a web interface! 🎵✨
