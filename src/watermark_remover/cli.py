import argparse
import sys
from pathlib import Path

from watermark_remover.config import GENERATORS
from watermark_remover.pipeline import run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="watermark-remover",
        description="Remove watermarks from AI-generated videos",
    )
    parser.add_argument(
        "--input", "-i",
        type=Path,
        required=True,
        help="Path to the input video file",
    )
    parser.add_argument(
        "--output", "-o",
        type=Path,
        required=True,
        help="Path for the output video file",
    )
    parser.add_argument(
        "--generator", "-g",
        type=str,
        required=True,
        choices=list(GENERATORS.keys()),
        help="Name of the AI video generator (determines watermark location)",
    )
    parser.add_argument(
        "--propainter-dir",
        type=Path,
        default=None,
        help="Path to ProPainter directory (default: ProPainter/ in repo root)",
    )
    parser.add_argument(
        "--keep-temp",
        action="store_true",
        help="Keep temporary directory after processing (for debugging)",
    )
    parser.add_argument(
        "--fp16",
        action="store_true",
        help="Use half-precision inference (lower VRAM usage)",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not args.input.exists():
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    propainter_dir = args.propainter_dir
    if propainter_dir is None:
        propainter_dir = Path(__file__).resolve().parent.parent.parent / "ProPainter"

    try:
        run(
            input_path=args.input,
            output_path=args.output,
            generator=args.generator,
            propainter_dir=propainter_dir,
            keep_temp=args.keep_temp,
            fp16=args.fp16,
        )
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
