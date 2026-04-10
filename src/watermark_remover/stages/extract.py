import subprocess
from pathlib import Path


def extract_frames(input_video: Path, frames_dir: Path) -> int:
    """Extract all frames as a PNG sequence. Returns frame count."""
    frames_dir.mkdir(parents=True, exist_ok=True)

    result = subprocess.run(
        [
            "ffmpeg",
            "-i", str(input_video),
            "-qscale:v", "1",
            "-qmin", "1",
            "-qmax", "1",
            "-vsync", "0",
            str(frames_dir / "%06d.png"),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Frame extraction failed: {result.stderr}")

    frame_count = len(list(frames_dir.glob("*.png")))
    if frame_count == 0:
        raise RuntimeError("No frames were extracted from the video")

    print(f"Extracted {frame_count} frames")
    return frame_count


def extract_audio(input_video: Path, audio_path: Path) -> bool:
    """Extract audio track. Returns False if video has no audio."""
    result = subprocess.run(
        [
            "ffmpeg",
            "-i", str(input_video),
            "-vn",
            "-acodec", "copy",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print("No audio track found (or extraction failed), continuing without audio")
        return False

    print("Extracted audio track")
    return True
