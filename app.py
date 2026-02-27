from flask import Flask, render_template_string, request, jsonify, send_file, send_from_directory
from yt_dlp import YoutubeDL
import os
import uuid
import threading
import json
from pathlib import Path
from datetime import datetime

app = Flask(__name__)

# Configuration
DOWNLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'downloads')
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
app.config['DOWNLOAD_FOLDER'] = DOWNLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5000 * 1024 * 1024  # 5GB max

# Task status tracking
tasks = {}

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>KPL VidoYT - Free YouTube Downloader 4K MP3</title>
    <meta name="description" content="Download YouTube videos in 4K, 1080p, 720p and convert to MP3 with KPL VidoYT">
    <meta name="keywords" content="youtube downloader, yt mp3, 4k video download, youtube to mp3, video converter">
    <meta name="theme-color" content="#000000">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #000000 0%, #1a1a1a 100%);
            color: #ffffff;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 900px;
            margin: 0 auto;
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
            padding: 20px 0;
        }
        
        .logo {
            font-size: 48px;
            font-weight: 900;
            background: linear-gradient(135deg, #00ff00 0%, #00cc00 50%, #00ff00 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
            letter-spacing: 2px;
            text-shadow: 0 0 20px rgba(0, 255, 0, 0.3);
        }
        
        .tagline {
            color: #00ff00;
            font-size: 14px;
            letter-spacing: 1px;
            opacity: 0.8;
        }
        
        .main-card {
            background: rgba(20, 20, 20, 0.9);
            border: 2px solid #006400;
            border-radius: 15px;
            padding: 40px;
            margin-bottom: 30px;
            box-shadow: 0 0 30px rgba(0, 255, 0, 0.1);
        }
        
        .input-group {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        
        input[type="url"] {
            flex: 1;
            min-width: 250px;
            padding: 15px 20px;
            border: 2px solid #006400;
            border-radius: 8px;
            background: #0a0a0a;
            color: #00ff00;
            font-size: 16px;
            transition: all 0.3s ease;
        }
        
        input[type="url"]:focus {
            outline: none;
            border-color: #00ff00;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
        }
        
        input[type="url"]::placeholder {
            color: #006400;
        }
        
        .button-group {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
            gap: 10px;
            margin-bottom: 20px;
        }
        
        button {
            padding: 12px 20px;
            border: 2px solid #006400;
            border-radius: 8px;
            background: #000000;
            color: #00ff00;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        button:hover {
            background: #006400;
            color: #000000;
            box-shadow: 0 0 20px rgba(0, 255, 0, 0.4);
            transform: translateY(-2px);
        }
        
        button.active {
            background: #00ff00;
            color: #000000;
            box-shadow: 0 0 20px rgba(0, 255, 0, 0.6);
        }
        
        .download-btn {
            grid-column: 1 / -1;
            padding: 15px;
            font-size: 16px;
            background: linear-gradient(135deg, #006400 0%, #00ff00 100%);
            color: #000000;
            border: none;
        }
        
        .download-btn:hover {
            background: linear-gradient(135deg, #00ff00 0%, #006400 100%);
        }
        
        .download-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .progress-container {
            margin-bottom: 20px;
            display: none;
        }
        
        .progress-container.active {
            display: block;
        }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: #0a0a0a;
            border-radius: 10px;
            overflow: hidden;
            border: 1px solid #006400;
            margin-bottom: 10px;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #006400 0%, #00ff00 100%);
            width: 0%;
            transition: width 0.3s ease;
            box-shadow: 0 0 10px rgba(0, 255, 0, 0.5);
        }
        
        .progress-text {
            color: #00ff00;
            font-size: 14px;
            text-align: center;
        }
        
        .status-message {
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: none;
            border-left: 4px solid #00ff00;
            background: rgba(0, 255, 0, 0.1);
            color: #00ff00;
        }
        
        .status-message.error {
            border-left-color: #ff0000;
            background: rgba(255, 0, 0, 0.1);
            color: #ff6666;
            display: block;
        }
        
        .status-message.success {
            border-left-color: #00ff00;
            background: rgba(0, 255, 0, 0.1);
            color: #00ff00;
            display: block;
        }
        
        .tools-section {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 30px;
        }
        
        .tool-card {
            background: rgba(20, 20, 20, 0.8);
            border: 2px solid #006400;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
            transition: all 0.3s ease;
        }
        
        .tool-card:hover {
            border-color: #00ff00;
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.2);
            transform: translateY(-5px);
        }
        
        .tool-icon {
            font-size: 32px;
            margin-bottom: 10px;
        }
        
        .tool-name {
            color: #00ff00;
            font-weight: 600;
            margin-bottom: 10px;
            font-size: 14px;
        }
        
        .tool-link {
            color: #00ff00;
            text-decoration: none;
            font-size: 12px;
            padding: 8px 12px;
            border: 1px solid #006400;
            border-radius: 5px;
            display: inline-block;
            transition: all 0.3s ease;
        }
        
        .tool-link:hover {
            background: #006400;
            color: #000000;
        }
        
        .social-section {
            background: rgba(20, 20, 20, 0.9);
            border: 2px solid #006400;
            border-radius: 15px;
            padding: 30px;
            margin-top: 30px;
            text-align: center;
        }
        
        .social-title {
            color: #00ff00;
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 20px;
            text-transform: uppercase;
            letter-spacing: 2px;
        }
        
        .social-links {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
        }
        
        .social-link {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 12px 20px;
            background: #000000;
            border: 2px solid #006400;
            border-radius: 8px;
            color: #00ff00;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s ease;
            font-size: 14px;
        }
        
        .social-link:hover {
            background: #006400;
            color: #000000;
            transform: scale(1.05);
            box-shadow: 0 0 15px rgba(0, 255, 0, 0.3);
        }
        
        .footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #006400;
            font-size: 12px;
            border-top: 1px solid #006400;
        }
        
        @media (max-width: 768px) {
            .logo {
                font-size: 36px;
            }
            
            .main-card {
                padding: 20px;
            }
            
            .input-group {
                flex-direction: column;
            }
            
            input[type="url"] {
                min-width: 100%;
            }
            
            .button-group {
                grid-template-columns: repeat(auto-fit, minmax(80px, 1fr));
            }
            
            .tools-section {
                grid-template-columns: 1fr;
            }
            
            .social-links {
                grid-template-columns: 1fr;
            }
        }
        
        .loading {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #00ff00;
            animation: pulse 1.5s ease-in-out infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">🎬 KPL VidoYT</div>
            <div class="tagline">FREE YOUTUBE DOWNLOADER • 4K • MP3</div>
        </div>
        
        <div class="main-card">
            <div class="input-group">
                <input type="url" id="videoUrl" placeholder="Paste YouTube URL here..." />
            </div>
            
            <div class="button-group">
                <button onclick="selectFormat('video')">🎥 VIDEO</button>
                <button onclick="selectFormat('mp3')">🎵 MP3</button>
                <button onclick="selectQuality('2160')">4K</button>
                <button onclick="selectQuality('1080')">1080p</button>
                <button onclick="selectQuality('720')">720p</button>
                <button class="download-btn" onclick="startDownload()">🚀 DOWNLOAD START</button>
            </div>
            
            <div class="progress-container" id="progressContainer">
                <div class="progress-bar">
                    <div class="progress-fill" id="progressFill"></div>
                </div>
                <div class="progress-text" id="progressText">Initializing...</div>
            </div>
            
            <div class="status-message" id="statusMessage"></div>
        </div>
        
        <div class="tools-section">
            <div class="tool-card">
                <div class="tool-icon">📊</div>
                <div class="tool-name">YouTube SEO</div>
                <a href="https://www.youtube.com" class="tool-link" target="_blank">Open Tool</a>
            </div>
            <div class="tool-card">
                <div class="tool-icon">💡</div>
                <div class="tool-name">Shorts Ideas</div>
                <a href="https://www.youtube.com/shorts" class="tool-link" target="_blank">Explore</a>
            </div>
            <div class="tool-card">
                <div class="tool-icon">🎨</div>
                <div class="tool-name">Thumbnail Maker</div>
                <a href="https://thumbrio-thumbnail.vercel.app" class="tool-link" target="_blank">Create</a>
            </div>
        </div>
        
        <div class="social-section">
            <div class="social-title">📱 Connect With Us</div>
            <div class="social-links">
                <a href="https://wa.me/918218829942" class="social-link" target="_blank">
                    💬 WhatsApp
                </a>
                <a href="https://instagram.com/kpl_study_3" class="social-link" target="_blank">
                    📸 Instagram
                </a>
                <a href="https://t.me/Kplboy" class="social-link" target="_blank">
                    ✈️ Telegram
                </a>
                <a href="mailto:viraaj.technode@gmail.com" class="social-link" target="_blank">
                    📧 Contact
                </a>
            </div>
        </div>
        
        <div class="footer">
            <p>© 2024 KPL VidoYT. All rights reserved. | Download responsibly.</p>
            <p>Contact: @viraaj.technode</p>
        </div>
    </div>
    
    <script>
        let selectedFormat = 'video';
        let selectedQuality = '720';
        
        function selectFormat(format) {
            selectedFormat = format;
            document.querySelectorAll('.button-group button').forEach(btn => {
                if (btn.textContent.includes('VIDEO') || btn.textContent.includes('MP3')) {
                    btn.classList.remove('active');
                }
            });
            event.target.classList.add('active');
        }
        
        function selectQuality(quality) {
            selectedQuality = quality;
            document.querySelectorAll('.button-group button').forEach(btn => {
                if (btn.textContent.includes('K') || btn.textContent.includes('p')) {
                    btn.classList.remove('active');
                }
            });
            event.target.classList.add('active');
        }
        
        function showStatus(message, isError = false) {
            const statusEl = document.getElementById('statusMessage');
            statusEl.textContent = message;
            statusEl.className = 'status-message ' + (isError ? 'error' : 'success');
        }
        
        function updateProgress(percent, message) {
            const progressContainer = document.getElementById('progressContainer');
            const progressFill = document.getElementById('progressFill');
            const progressText = document.getElementById('progressText');
            
            progressContainer.classList.add('active');
            progressFill.style.width = percent + '%';
            progressText.textContent = message;
        }
        
        async function startDownload() {
            const url = document.getElementById('videoUrl').value.trim();
            
            if (!url) {
                showStatus('❌ Please enter a YouTube URL', true);
                return;
            }
            
            if (!url.includes('youtube.com') && !url.includes('youtu.be')) {
                showStatus('❌ Please enter a valid YouTube URL', true);
                return;
            }
            
            const btn = document.querySelector('.download-btn');
            btn.disabled = true;
            
            try {
                updateProgress(10, 'Starting download...');
                
                const response = await fetch('/api/download', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        url: url,
                        format: selectedFormat,
                        quality: selectedQuality
                    })
                });
                
                const data = await response.json();
                
                if (!response.ok) {
                    throw new Error(data.error || 'Download failed');
                }
                
                const taskId = data.task_id;
                updateProgress(30, 'Processing video...');
                
                // Poll for completion
                let completed = false;
                let attempts = 0;
                const maxAttempts = 120; // 2 minutes timeout
                
                while (!completed && attempts < maxAttempts) {
                    await new Promise(resolve => setTimeout(resolve, 1000));
                    
                    const statusResponse = await fetch(`/api/status/${taskId}`);
                    const statusData = await statusResponse.json();
                    
                    if (statusData.ready) {
                        completed = true;
                        updateProgress(90, 'Preparing download...');
                        
                        // Trigger download
                        window.location.href = `/download/${statusData.file}`;
                        
                        setTimeout(() => {
                            updateProgress(100, '✅ Download complete!');
                            showStatus('✅ Download started! Check your downloads folder.', false);
                        }, 500);
                    } else {
                        const percent = 30 + (attempts / maxAttempts) * 60;
                        updateProgress(percent, statusData.status || 'Processing...');
                    }
                    
                    attempts++;
                }
                
                if (!completed) {
                    throw new Error('Download timeout');
                }
                
            } catch (error) {
                showStatus('❌ ' + error.message, true);
                updateProgress(0, 'Error occurred');
            } finally {
                btn.disabled = false;
            }
        }
        
        // Enter key support
        document.getElementById('videoUrl').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                startDownload();
            }
        });
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/download', methods=['POST'])
def download():
    try:
        data = request.json
        url = data.get('url', '')
        format_type = data.get('format', 'video')
        quality = data.get('quality', '720')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        task_id = str(uuid.uuid4())
        tasks[task_id] = {
            'status': 'initializing',
            'ready': False,
            'file': None,
            'error': None
        }
        
        # Start download in background thread
        thread = threading.Thread(
            target=download_worker,
            args=(task_id, url, format_type, quality)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({'task_id': task_id}), 202
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/status/<task_id>')
def status(task_id):
    if task_id not in tasks:
        return jsonify({'error': 'Task not found'}), 404
    
    task = tasks[task_id]
    return jsonify({
        'status': task['status'],
        'ready': task['ready'],
        'file': task['file'],
        'error': task['error']
    })

@app.route('/download/<filename>')
def download_file(filename):
    try:
        filepath = os.path.join(DOWNLOAD_FOLDER, filename)
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def download_worker(task_id, url, format_type, quality):
    try:
        tasks[task_id]['status'] = 'downloading'
        
        output_template = os.path.join(DOWNLOAD_FOLDER, '%(title)s.%(ext)s')
        
        ydl_opts = {
            'quiet': False,
            'no_warnings': False,
            'outtmpl': output_template,
            'progress_hooks': [lambda d: progress_hook(task_id, d)],
        }
        
        if format_type == 'mp3':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            # Video format
            if quality == '2160':
                ydl_opts['format'] = 'bestvideo[height<=2160]+bestaudio/best'
            elif quality == '1080':
                ydl_opts['format'] = 'bestvideo[height<=1080]+bestaudio/best'
            else:
                ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best'
        
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
            # For MP3, the filename changes after postprocessing
            if format_type == 'mp3':
                filename = filename.rsplit('.', 1)[0] + '.mp3'
            
            tasks[task_id]['file'] = os.path.basename(filename)
            tasks[task_id]['ready'] = True
            tasks[task_id]['status'] = 'completed'
    
    except Exception as e:
        tasks[task_id]['error'] = str(e)
        tasks[task_id]['status'] = 'error'

def progress_hook(task_id, d):
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', '0%').strip().replace('%', '')
        tasks[task_id]['status'] = f'Downloading: {percent}%'
    elif d['status'] == 'processing':
        tasks[task_id]['status'] = 'Processing audio...'

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
