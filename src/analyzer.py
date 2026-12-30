"""Basic file inspection: hash, size, header bytes, and magic-byte type."""

import hashlib
import logging
import sys
from pathlib import Path
from typing import Any, Optional, Sequence

from src.exceptions import AnalysisError
from src.logging_config import configure_logging
from src.magic import detect_file_type
from src.report import format_json, format_report

__all__ = ["AnalysisError", "analyze_file", "detect_file_type", "main"]

logger = logging.getLogger(__name__)

CHUNK_SIZE = 65536
HEADER_SIZE = 16
MAGIC_SIZE = 512
USAGE = "Usage: python -m src.analyzer <file> [--json]"


def analyze_file(file_path: str | Path) -> dict[str, Any]:
    """Inspect a file and return its name, size, SHA-256 hash, and header.

    The header is the first 16 bytes rendered as space-separated hex; it is
    empty for an empty file. Raises AnalysisError when the path is missing,
    is not a regular file, or cannot be read.
    """
    path = Path(file_path)
    logger.info("analyze_start path=%s", path)
    if "\0" in str(file_path):
        logger.warning("analyze_rejected path=%s reason=file_not_found", path)
        raise AnalysisError(f"File not found: {path}")
    try:
        exists = path.exists()
    except (OSError, ValueError):
        exists = False
    if not exists:
        logger.warning("analyze_rejected path=%s reason=file_not_found", path)
        raise AnalysisError(f"File not found: {path}")
    try:
        is_regular = path.is_file()
    except (OSError, ValueError):
        is_regular = False
    if not is_regular:
        logger.warning("analyze_rejected path=%s reason=not_a_regular_file", path)
        raise AnalysisError(f"Path is not a regular file: {path}")
    digest = hashlib.sha256()
    size = 0
    header = b""
    try:
        with path.open("rb") as handle:
            while True:
                chunk = handle.read(CHUNK_SIZE)
                if not chunk:
                    break
                if size == 0:
                    header = chunk[:MAGIC_SIZE]
                size += len(chunk)
                digest.update(chunk)
    except OSError as exc:
        logger.error("analyze_failed path=%s error=%s", path, exc)
        raise AnalysisError(f"Could not read file: {path}") from exc
    result = {
        "name": path.name,
        "size_bytes": size,
        "sha256": digest.hexdigest(),
        "header_hex": " ".join(f"{byte:02x}" for byte in header[:HEADER_SIZE]),
        "file_type": detect_file_type(header),
    }
    logger.info("analyze_done name=%s size_bytes=%s", path.name, size)
    return result


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the command-line interface.

    Prints the report (or JSON with --json) and returns 0 on success.
    Exits with code 2 and a short message on stderr for any failure.
    """
    configure_logging()
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [arg for arg in args if arg != "--json"]
    if len(args) != 1:
        print(USAGE, file=sys.stderr)
        sys.exit(2)
    try:
        result = analyze_file(args[0])
    except AnalysisError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(2)
    except Exception as exc:
        logger.error(
            "analyze_unhandled_error type=%s error=%s", type(exc).__name__, exc
        )
        print(f"Error: unexpected error: {exc}", file=sys.stderr)
        sys.exit(2)
    print(format_json(result) if json_mode else format_report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
