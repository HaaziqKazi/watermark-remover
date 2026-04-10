import subprocess
import sys
from pathlib import Path


def inpaint(
    frames_dir: Path,
    mask_path: Path,
    output_dir: Path,
    propainter_dir: Path,
    fp16: bool = False,
) -> Path:
    """Run ProPainter inpainting. Returns path to cleaned frames directory."""
    inference_script = propainter_dir / "inference_propainter.py"
    if not inference_script.exists():
        raise RuntimeError(
            f"ProPainter inference script not found at {inference_script}. "
            "Make sure the ProPainter submodule is initialized: "
            "git submodule update --init"
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        str(inference_script),
        "--video", str(frames_dir),
        "--mask", str(mask_path),
        "--output", str(output_dir),
        "--save_frames",
    ]
    if fp16:
        cmd.append("--fp16")

    print("Running ProPainter inpainting (this may take a while)...")
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=str(propainter_dir),
    )
    if result.returncode != 0:
        raise RuntimeError(f"ProPainter inpainting failed: {result.stderr}")

    # ProPainter saves PNGs under output_dir/<input_dir_name>/frames/
    cleaned_frames_dir = output_dir / frames_dir.name / "frames"
    if not cleaned_frames_dir.exists():
        raise RuntimeError(
            f"Expected ProPainter output at {cleaned_frames_dir} but not found"
        )

    print(f"Inpainting complete. Cleaned frames at {cleaned_frames_dir}")
    return cleaned_frames_dir
