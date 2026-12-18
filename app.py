from flask import Flask, request, send_file
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
import subprocess
import math

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        video = request.files.get("video")
        if not video:
            return "Please select a video.", 400

        try:
            start = float(request.form["start"])
            duration = float(request.form["duration"])
            if not math.isfinite(start) or not math.isfinite(duration):
                raise ValueError()
            if start < 0 or not 0 < duration <= 60:
                raise ValueError()
        except ValueError:
            return "Invalid video timing.", 400

        with TemporaryDirectory() as folder:
            source = Path(folder) / "input.mp4"
            output = Path(folder) / "edited.mp4"
            video.save(source)

            try:
                subprocess.run([
                    "ffmpeg", "-nostdin",
                    "-ss", str(start),
                    "-f", "mov",
                    "-i", str(source),
                    "-t", str(duration),
                    "-c:v", "libx264",
                    "-pix_fmt", "yuv420p",
                    "-c:a", "aac",
                    "-movflags", "+faststart",
                    str(output)
                ], check=True, timeout=180)
            except (subprocess.SubprocessError, OSError):
                return "Video editing failed.", 400

            return send_file(
                BytesIO(output.read_bytes()),
                mimetype="video/mp4",
                as_attachment=True,
                download_name="RJ-edited.mp4"
            )

    return """
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <body style="background:#101010;color:white;padding:20px;font-family:Arial">
    <h1 style="color:#D4AF37">RJ AI VIDEO EDITOR</h1>
    <p>Mobile Video Editing Studio | V0.3</p>
    <form method="post" enctype="multipart/form-data">
    <h3>Upload Video</h3>
    <input type="file" name="video" accept=".mp4,.mov" required>
    <h3>Start Time (Seconds)</h3>
    <input type="number" name="start" value="0" min="0" required>
    <h3>Duration (Seconds)</h3>
    <input type="number" name="duration" value="3" min="1" max="60" required>
    <br><br>
    <button style="background:#D4AF37;padding:16px;width:100%;border:0;border-radius:8px;font-weight:bold">
    EDIT & DOWNLOAD VIDEO
    </button>
    </form><p><a href="/join" style="color:#D4AF37">JOIN MULTIPLE VIDEOS</a></p>
    </body>
    """

from join_video import join_bp
app.register_blueprint(join_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
