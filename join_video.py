from flask import Blueprint, request, send_file
join_bp = Blueprint("join", __name__)

@join_bp.get("/join")
def join_page():
    return """<meta name="viewport" content="width=device-width, initial-scale=1"><h1>RJ VIDEO JOIN</h1><form method="post" enctype="multipart/form-data"><input type="file" name="videos" accept=".mp4,.mov" multiple required><button>JOIN VIDEOS</button></form>"""

import subprocess
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO

def normalize(source, target):
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(source)], timeout=30))
    if not 0 < float(info["format"]["duration"]) <= 60:
        raise ValueError("Invalid duration")
    audio = any(s["codec_type"] == "audio" for s in info["streams"])
    cmd = ["ffmpeg", "-nostdin", "-i", str(source)]
    if not audio:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    cmd += ["-map", "0:v:0", "-map", "0:a:0" if audio else "1:a:0", "-vf", "scale=720:1280:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30", "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-af", "apad", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-shortest", str(target)]
    subprocess.run(cmd, check=True, timeout=180)

@join_bp.post("/join")
def join_process():
    videos = request.files.getlist("videos")
    if not 2 <= len(videos) <= 4:
        return "Select 2 to 4 videos.", 400
    with TemporaryDirectory() as folder:
        root = Path(folder)
        try:
            for i, video in enumerate(videos):
                source = root / f"input{i}.mp4"
                video.save(source)
                normalize(source, root / f"clip{i}.mp4")
            listing = root / "list.txt"
            listing.write_text("".join(f"file clip{i}.mp4\n" for i in range(len(videos))))
            output = root / "joined.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-f", "concat", "-safe", "1", "-i", str(listing), "-c", "copy", str(output)], check=True, timeout=120)
            return send_file(BytesIO(output.read_bytes()), mimetype="video/mp4", as_attachment=True, download_name="RJ-Joined.mp4")
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            return "Video joining failed.", 400
