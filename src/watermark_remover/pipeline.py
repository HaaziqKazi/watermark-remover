import shutil
import tempfile
from pathlib import Path

from watermark_remover.config import GENERATORS
from watermark_remover.utils import check_ffmpeg, get_video_fps, get_video_resolution


def run(
    input_path: Path,
    output_path: Path,
    generator: str,
    propainter_dir: Path,
    keep_temp: bool = False,
    fp16: bool = False,
) -> None:
    # Validate
    check_ffmpeg()

    if generator not in GENERATORS:
        raise ValueError(f"Unknown generator: {generator}. Available: {list(GENERATORS.keys())}")

    if not propainter_dir.exists():
        raise RuntimeError(
            f"ProPainter directory not found at {propainter_dir}. "
            "Run: git submodule update --init"
        )

    # Check resolution
    gen_config = GENERATORS[generator]
    expected_res = gen_config["resolution"]
    actual_res = get_video_resolution(input_path)
    if actual_res != expected_res:
        print(
            f"Warning: video resolution {actual_res} does not match "
            f"expected {expected_res} for {generator}"
        )

    fps = get_video_fps(input_path)
    print(f"Input: {input_path} ({actual_res[0]}x{actual_res[1]} @ {fps:.2f} fps)")

    tmp_dir = Path(tempfile.mkdtemp(prefix="wmr_"))
    print(f"Temp directory: {tmp_dir}")

    try:
        frames_dir = tmp_dir / "frames"
        audio_path = tmp_dir / "audio.aac"
        mask_path = tmp_dir / "mask.png"
        inpainted_dir = tmp_dir / "inpainted"

        from watermark_remover.stages.extract import extract_frames, extract_audio
        from watermark_remover.stages.mask import generate_mask
        from watermark_remover.stages.inpaint import inpaint
        from watermark_remover.stages.reassemble import reassemble

        # Stage 1: Extract frames and audio
        print("\n--- Stage 1: Extracting frames and audio ---")
        extract_frames(input_path, frames_dir)
        has_audio = extract_audio(input_path, audio_path)

        # Stage 2: Generate mask
        print("\n--- Stage 2: Generating watermark mask ---")
        generate_mask(generator, mask_path)

        # Stage 3: Inpaint
        print("\n--- Stage 3: Inpainting watermark region ---")
        cleaned_frames_dir = inpaint(
            frames_dir=frames_dir,
            mask_path=mask_path,
            output_dir=inpainted_dir,
            propainter_dir=propainter_dir,
            fp16=fp16,
        )

        # Stage 4: Reassemble
        print("\n--- Stage 4: Reassembling video ---")
        reassemble(
            frames_dir=cleaned_frames_dir,
            audio_path=audio_path if has_audio else None,
            output_path=output_path,
            fps=fps,
        )

        print("\nDone!")

    finally:
        if keep_temp:
            print(f"Temp directory kept at: {tmp_dir}")
        else:
            shutil.rmtree(tmp_dir, ignore_errors=True)
