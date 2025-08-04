from flask import Flask, request, send_file, render_template_string, jsonify
import yt_dlp
import os
import re

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>LEADER G-MAN Video Downloader</title>
    <style>
        body {
            background: linear-gradient(to right, red, yellow);
            color: black;
            font-family: Arial, sans-serif;
            padding-top: 50px;
            margin: 0;
            display: flex;
            min-height: 100vh;
            flex-direction: column;
            align-items: center;
        }
        #container {
            max-width: 700px;
            width: 90%;
            background: #fff3e0;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 0 10px rgba(0,0,0,0.3);
            position: relative;
        }
        input[type="text"] {
            width: 100%;
            padding: 10px;
            font-size: 1rem;
            border-radius: 6px;
            border: 1px solid #ccc;
            box-sizing: border-box;
        }
        button {
            padding: 10px 20px;
            margin: 10px 5px 0 0;
            border: none;
            background-color: #ff5722;
            color: white;
            font-weight: bold;
            border-radius: 6px;
            cursor: pointer;
            font-size: 1rem;
        }
        button:hover {
            background-color: #e64a19;
        }
        img {
            margin-top: 20px;
            max-width: 100%;
            border-radius: 8px;
            box-shadow: 0 0 5px #aaa;
        }
        select {
            padding: 8px;
            margin-top: 10px;
            font-size: 1rem;
            border-radius: 6px;
            border: 1px solid #ccc;
        }
        #info {
            margin-top: 20px;
        }
        /* Sağ ve sol kırmızı kutular */
        #left-box, #right-box {
            position: fixed;
            top: 20%;
            width: 160px;
            padding: 15px;
            background-color: #b71c1c; /* koyu kırmızı */
            color: white;
            font-weight: bold;
            border-radius: 12px;
            box-shadow: 0 0 10px rgba(0,0,0,0.5);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            text-align: center;
            z-index: 9999;
        }
        #left-box {
            left: 10px;
        }
        #right-box {
            right: 10px;
        }
        #left-box a, #right-box a {
            color: #ffccbc;
            text-decoration: none;
            display: block;
            margin-top: 8px;
            font-size: 0.9rem;
        }
        #left-box a:hover, #right-box a:hover {
            color: #fff;
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div id="left-box">
        STEAM GRUBUMUZ<br>
        <a href="https://s.team/chat/ham6bP2Y" target="_blank">https://s.team/chat/ham6bP2Y</a>
    </div>
    <div id="right-box">
        INSTAGRAM GRUBUMUZ<br>
        <a href="https://ig.me/j/AbaRUb2ak9WtM9vr/" target="_blank">https://ig.me/j/AbaRUb2ak9WtM9vr/</a>
    </div>

    <div id="container">
        <h1>LEADER G-MAN Video Downloader</h1>
        <input type="text" id="url" placeholder="Video Linkini Yapıştır">
        <button onclick="getInfo()">Bilgileri Getir</button>
        <div id="info"></div>
    </div>

    <script>
        function getInfo() {
            const url = document.getElementById('url').value;
            fetch('/info', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url })
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert(data.error);
                } else {
                    document.getElementById('info').innerHTML = `
                        <h2>${data.title}</h2>
                        <img src="${data.thumbnail}">
                        <p>Süre: ${data.duration}</p>
                        <select id="quality">
                            <option value="best">En İyi Kalite</option>
                            <option value="720">720p</option>
                            <option value="480">480p</option>
                            <option value="360">360p</option>
                        </select>
                        <br>
                        <select id="audioformat">
                            <option value="mp3">MP3</option>
                            <option value="flac">FLAC</option>
                            <option value="wav">WAV</option>
                        </select>
                        <br>
                        <button onclick="downloadVideo('mp4')">MP4 İndir</button>
                        <button onclick="downloadAudio()">Ses İndir</button>
                    `;
                }
            });
        }

        function downloadVideo(format) {
            const url = document.getElementById('url').value;
            const quality = document.getElementById('quality').value;
            window.location.href = `/download?url=${encodeURIComponent(url)}&format=${format}&quality=${quality}`;
        }

        function downloadAudio() {
            const url = document.getElementById('url').value;
            const quality = 'bestaudio';
            const audioformat = document.getElementById('audioformat').value;
            window.location.href = `/download?url=${encodeURIComponent(url)}&format=${audioformat}&quality=${quality}`;
        }
    </script>
</body>
</html>
"""

def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "", name)

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/info', methods=['POST'])
def info():
    data = request.get_json()
    url = data.get('url')
    if not url:
        return jsonify({'error': 'URL boş olamaz'})
    try:
        ydl_opts = {'quiet': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(url, download=False)
            duration = info_dict.get('duration', 0)
            minutes = duration // 60
            seconds = duration % 60
            return jsonify({
                'title': info_dict.get('title'),
                'thumbnail': info_dict.get('thumbnail'),
                'duration': f'{minutes} dk {seconds} sn'
            })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/download')
def download():
    url = request.args.get('url')
    format_type = request.args.get('format', 'mp4')
    quality = request.args.get('quality', 'best')

    DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
    DOWNLOAD_FOLDER = os.path.join(DESKTOP, "downloads")

    if not os.path.exists(DOWNLOAD_FOLDER):
        os.makedirs(DOWNLOAD_FOLDER)

    ydl_opts_info = {'quiet': True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts_info) as ydl:
            info_dict = ydl.extract_info(url, download=False)
            title = info_dict.get('title', 'video')
    except Exception as e:
        return jsonify({'error': f'Bilgi alınamadı: {str(e)}'})

    safe_title = sanitize_filename(title)
    output_template = os.path.join(DOWNLOAD_FOLDER, f"{safe_title}.%(ext)s")

    if quality == 'best':
        format_str = 'bestvideo+bestaudio'
    else:
        format_str = f'bestvideo[height<={quality}]+bestaudio/best'

    postprocessors = []
    postprocessor_args = ['-c:v', 'libx264', '-c:a', 'aac', '-strict', 'experimental']

    if format_type in ['mp3', 'flac', 'wav']:
        postprocessors = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': format_type,
            'preferredquality': '192',
        }]
        format_str = 'bestaudio'
        postprocessor_args = ['-c:a', format_type]

    ydl_opts = {
        'outtmpl': output_template,
        'format': format_str,
        'postprocessors': postprocessors,
        'merge_output_format': 'mp4' if format_type == 'mp4' else None,
        'postprocessor_args': postprocessor_args,
        'quiet': True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        downloaded_ext = format_type if format_type in ['mp3', 'flac', 'wav'] else 'mp4'
        final_file = os.path.join(DOWNLOAD_FOLDER, f"{safe_title}.{downloaded_ext}")
        return send_file(final_file, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True)
