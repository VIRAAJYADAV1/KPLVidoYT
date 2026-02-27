# 🎬 KPL VidoYT - Free YouTube Downloader

**Download YouTube videos in 4K, 1080p, 720p and convert to MP3 instantly!**

---

## ✨ Features

- 🎥 **Video Download**: Download in 4K (2160p), 1080p, and 720p
- 🎵 **MP3 Conversion**: Extract audio as high-quality MP3 (192kbps)
- ⚡ **Fast Processing**: Real-time progress tracking
- 📱 **Mobile Responsive**: Works perfectly on all devices
- 🎨 **Modern UI**: Black & Green theme with smooth animations
- 🔗 **Social Integration**: Direct links to WhatsApp, Instagram, Telegram
- 🎯 **Tools**: YouTube SEO, Shorts Ideas, Thumbnail Maker

---

## 🚀 Quick Start

### Local Development

1. **Clone or download the project**
   ```bash
   git clone https://github.com/yourusername/Kplnishadwebapp.git
   cd Kplnishadwebapp
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Open in browser**
   ```
   http://localhost:5000
   ```

---

## 📂 Project Structure

```
Kplnishadwebapp/
├── app.py              # Flask backend with API endpoints
├── requirements.txt    # Python dependencies
├── Procfile           # Deployment configuration
├── runtime.txt        # Python version
├── README.md          # This file
└── downloads/         # Downloaded files (auto-created)
```

---

## 🔧 API Endpoints

### POST `/api/download`
Start a new download task

**Request:**
```json
{
  "url": "https://www.youtube.com/watch?v=...",
  "format": "video",
  "quality": "720"
}
```

**Response:**
```json
{
  "task_id": "uuid-string"
}
```

### GET `/api/status/<task_id>`
Check download status

**Response:**
```json
{
  "status": "downloading",
  "ready": false,
  "file": null,
  "error": null
}
```

### GET `/download/<filename>`
Download the completed file

---

## 🌐 Deployment Options

### Option 1: GitHub Pages + Custom Domain

1. **Create GitHub repository**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/yourusername/Kplnishadwebapp.git
   git push -u origin main
   ```

2. **Enable GitHub Pages**
   - Go to Settings → Pages
   - Select main branch
   - Set custom domain (if you have one)

3. **Point custom domain to GitHub Pages**
   - Add CNAME record in DNS settings
   - Value: `yourusername.github.io`

### Option 2: Heroku Deployment

1. **Install Heroku CLI**
   ```bash
   npm install -g heroku
   heroku login
   ```

2. **Create and deploy**
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

3. **View logs**
   ```bash
   heroku logs --tail
   ```

### Option 3: Render Deployment

1. **Connect GitHub repository**
   - Go to render.com
   - Create new Web Service
   - Connect your GitHub repo

2. **Configure**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python app.py`

3. **Deploy**
   - Click Deploy
   - Wait for build completion

### Option 4: Railway Deployment

1. **Connect GitHub**
   - Go to railway.app
   - Create new project from GitHub

2. **Configure environment**
   - Railway auto-detects Python
   - Sets PORT automatically

3. **Deploy**
   - Push to main branch
   - Auto-deploys

---

## 📋 Requirements

- **Python**: 3.12.1+
- **Flask**: 3.0.3
- **yt-dlp**: 2024.11.4
- **FFmpeg**: Required for MP3 conversion (install separately)

### Install FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
- Download from https://ffmpeg.org/download.html
- Add to PATH

---

## 🎯 Usage

1. **Paste YouTube URL**
   - Copy any YouTube video link
   - Paste into the input box

2. **Select Format**
   - 🎥 VIDEO: Download as MP4
   - 🎵 MP3: Convert to audio

3. **Choose Quality** (Video only)
   - 4K: 2160p (best quality)
   - 1080p: Full HD
   - 720p: HD (fastest)

4. **Click Download**
   - Watch progress bar
   - File auto-downloads when ready

---

## 🔗 Social Links

- **WhatsApp**: https://wa.me/918218829942
- **Instagram**: https://instagram.com/kpl_study_3
- **Telegram**: https://t.me/Kplboy
- **Contact**: @viraaj.technode
- **Thumbnail Tool**: https://thumbrio-thumbnail.vercel.app

---

## ⚙️ Configuration

### Environment Variables

```bash
PORT=5000                    # Server port
FLASK_ENV=production        # Environment
MAX_CONTENT_LENGTH=5000     # Max file size (MB)
```

### Customization

Edit `app.py` to:
- Change colors (search for `#006400` for green, `#000000` for black)
- Modify social links
- Adjust quality presets
- Change download folder

---

## 🐛 Troubleshooting

### "FFmpeg not found"
- Install FFmpeg (see Requirements section)
- Verify installation: `ffmpeg -version`

### "URL not recognized"
- Ensure it's a valid YouTube URL
- Try: `https://www.youtube.com/watch?v=...`

### "Download timeout"
- Check internet connection
- Try smaller video or lower quality
- Increase timeout in `app.py` (line ~180)

### "Permission denied"
- Ensure `downloads/` folder is writable
- Run: `chmod 755 downloads/`

---

## 📝 License

This project is provided as-is for educational purposes.

---

## 🙏 Credits

**Developed by**: KPL Study
**Contact**: @viraaj.technode
**Version**: 1.0.0

---

## ⚠️ Disclaimer

This tool is for downloading content you have permission to download. Respect copyright laws and YouTube's Terms of Service. The developers are not responsible for misuse.

---

**Made with ❤️ by KPL Study**
