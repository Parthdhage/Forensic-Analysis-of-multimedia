# Multimedia Metadata Inspector

A Streamlit learning project for inspecting audio/video files. It computes MD5, SHA-1 and SHA-256 hashes, asks ffprobe for container/stream metadata, optionally decodes a video frame and exports JSON. The repository name is historical: this tool does not detect edits, prove authenticity or provide a certified forensic chain of custody.

## Setup

Use Python 3.10 or later. Install FFmpeg from your OS package manager or the links at https://ffmpeg.org/download.html and ensure both `ffmpeg -version` and `ffprobe -version` work in your terminal. On Windows, add the distribution's bin directory to PATH and open a new terminal.

Create and activate a virtual environment, then:

```sh
python -m pip install -r requirements.txt
python -m streamlit run forensic_media_analyzer.py
```

Start with a short WAV or MP4. Media up to 50 MB is processed on the host machine. Temporary files and thumbnails are removed when analysis finishes, including when metadata extraction fails. Downloaded JSON retains file metadata and the original filename; use non-sensitive samples.

## Checks

```sh
python -m compileall -q forensic_media_analyzer.py media_analysis.py
python -m unittest discover -s tests -v
```

Tests check chunked hashing against known bytes and readable missing-tool/timeout handling. To check real decoding, install FFmpeg and upload one audio and one video file. A corrupt file should show a readable error.

## What changed

Fixed the module-level indentation that prevented startup. Split reusable helpers from the UI, bounded subprocess time, hashed in chunks, and replaced unmanaged temporary files with a temporary-directory context. The ffmpeg Python wrapper and Pillow are no longer needed because subprocess invokes FFmpeg directly and the UI receives image bytes.

See [change notes](docs/CHANGES.md).

Compare two exported JSON reports using the new comparison panel. It compares the reported SHA-256 values and metadata fields, not original files or the reports' trustworthiness. Network protocols are disabled for ffmpeg/ffprobe; processing untrusted files still requires an isolated worker and resource limits.
