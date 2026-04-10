import subprocess
from pathlib import Path


def reassemble(
    frames_dir: Path,
    audio_path: Path | None,
    output_path: Path,
    fps: float,
) -> None:
    """Encode cleaned frames back to video and mux audio track."""
    # Detect frame filename pattern by checking first file
    sample_frames = sorted(frames_dir.glob("*.png"))
    if not sample_frames:
        raise RuntimeError(f"No PNG frames found in {frames_dir}")

    first_name = sample_frames[0].stem
    num_digits = len(first_name)
    frame_pattern = f"%0{num_digits}d.png"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    if audio_path and audio_path.exists():
        # Encode video with audio in one pass
        temp_video = output_path.with_suffix(".tmp.mp4")
        _encode_frames(frames_dir, frame_pattern, fps, temp_video)
        _mux_audio(temp_video, audio_path, output_path)
        temp_video.unlink()
    else:
        _encode_frames(frames_dir, frame_pattern, fps, output_path)

    print(f"Output saved to {output_path}")


def _encode_frames(frames_dir: Path, pattern: str, fps: float, output: Path) -> None:
    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-framerate", str(fps),
            "-i", str(frames_dir / pattern),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "18",
            str(output),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Frame encoding failed: {result.stderr}")


def _mux_audio(video_path: Path, audio_path: Path, output_path: Path) -> None:
    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i", str(video_path),
            "-i", str(audio_path),
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            str(output_path),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Audio muxing failed: {result.stderr}")
