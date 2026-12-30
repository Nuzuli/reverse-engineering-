import tempfile
import unittest
from pathlib import Path

from src.analyzer import analyze_file
from src.magic import detect_file_type
from src.report import format_json, format_report


class TestDetectFileType(unittest.TestCase):
    def test_known_signatures(self):
        cases = {
            b"\x89PNG\r\n\x1a\nrest": "PNG image",
            b"\xff\xd8\xff\xe0rest": "JPEG image",
            b"GIF89a....": "GIF image",
            b"%PDF-1.7": "PDF document",
            b"PK\x03\x04rest": "ZIP archive",
            b"\x1f\x8brest": "GZIP archive",
            b"\x7fELFrest": "ELF executable",
            b"MZrest": "PE/Windows executable",
            b"SQLite format 3\x00": "SQLite database",
            b"RIFF\x00\x00\x00\x00WAVE": "WAV audio",
            b"RIFF\x00\x00\x00\x00WEBP": "WebP image",
        }
        for header, label in cases.items():
            with self.subTest(label=label):
                self.assertEqual(detect_file_type(header), label)

    def test_tar_ustar_offset(self):
        header = bytearray(512)
        header[257:262] = b"ustar"
        self.assertEqual(detect_file_type(bytes(header)), "TAR archive")

    def test_unknown_and_empty(self):
        self.assertEqual(detect_file_type(b"hello"), "unknown")
        self.assertEqual(detect_file_type(b""), "empty file")


class TestAnalyzeFileType(unittest.TestCase):
    def test_png_file_and_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 32)
            result = analyze_file(path)
        self.assertEqual(result["file_type"], "PNG image")
        self.assertIn("File type : PNG image", format_report(result))
        self.assertIn('"file_type": "PNG image"', format_json(result))


if __name__ == "__main__":
    unittest.main()
