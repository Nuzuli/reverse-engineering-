"""Detect a file type from its magic bytes (file signature)."""

__all__ = ["detect_file_type", "SIGNATURES"]

# (signature, label) checked in order; longer/more specific first.
SIGNATURES: tuple[tuple[bytes, str], ...] = (
    (b"\x89PNG\r\n\x1a\n", "PNG image"),
    (b"\xff\xd8\xff", "JPEG image"),
    (b"GIF87a", "GIF image"),
    (b"GIF89a", "GIF image"),
    (b"RIFF", "RIFF container"),  # refined below for WAV/WebP
    (b"BM", "BMP image"),
    (b"\x00\x00\x01\x00", "ICO image"),
    (b"%PDF-", "PDF document"),
    (b"PK\x03\x04", "ZIP archive"),
    (b"PK\x05\x06", "ZIP archive (empty)"),
    (b"PK\x07\x08", "ZIP archive (spanned)"),
    (b"\x1f\x8b", "GZIP archive"),
    (b"BZh", "BZIP2 archive"),
    (b"\xfd7zXZ\x00", "XZ archive"),
    (b"7z\xbc\xaf\x27\x1c", "7-Zip archive"),
    (b"Rar!\x1a\x07", "RAR archive"),
    (b"\x7fELF", "ELF executable"),
    (b"MZ", "PE/Windows executable"),
    (b"\xfe\xed\xfa\xce", "Mach-O executable"),
    (b"\xfe\xed\xfa\xcf", "Mach-O executable (64-bit)"),
    (b"\xcf\xfa\xed\xfe", "Mach-O executable (64-bit)"),
    (b"SQLite format 3\x00", "SQLite database"),
    (b"ID3", "MP3 audio"),
    (b"\xff\xfb", "MP3 audio"),
    (b"OggS", "OGG media"),
    (b"\x00\x00\x00\x18ftyp", "MP4 video"),
    (b"\x00\x00\x00\x20ftyp", "MP4 video"),
)


def detect_file_type(header: bytes) -> str:
    """Return a human-readable type label from the first bytes of a file.

    Pass up to the first 512 bytes so TAR (``ustar`` at offset 257) can be
    recognised too. Returns ``"unknown"`` when nothing matches and
    ``"empty file"`` for no bytes.
    """
    if not header:
        return "empty file"
    if header.startswith(b"RIFF") and len(header) >= 12:
        kind = header[8:12]
        if kind == b"WAVE":
            return "WAV audio"
        if kind == b"WEBP":
            return "WebP image"
    if len(header) >= 262 and header[257:262] == b"ustar":
        return "TAR archive"
    for signature, label in SIGNATURES:
        if header.startswith(signature):
            return label
    return "unknown"
