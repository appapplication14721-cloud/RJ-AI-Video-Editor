import subprocess
import shutil

def trim_video():
    source = input("Enter input video path: ")
    output = input("Enter output video path: ")
    start = input("Start time in seconds: ")
    duration = input("Duration in seconds: ")

    command = [
        "ffmpeg", "-n",
        "-ss", start,
        "-i", source,
        "-t", duration,
        "-c:v", "libx264",
        "-c:a", "aac",
        output
    ]

    subprocess.run(command, check=True)
    print("Video edited successfully!")

def main():
    print("RJ AI Video Editor")
    print("Version 0.1")

    if not shutil.which("ffmpeg"):
        print("Please install FFmpeg first.")
        return

    print("1. Trim Video")
    print("2. Exit")

    choice = input("Select option: ")

    if choice == "1":
        trim_video()

if __name__ == "__main__":
    main()
  
