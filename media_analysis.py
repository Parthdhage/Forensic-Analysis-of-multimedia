"""Small, independently testable helpers for a local media-inspection demo."""
import hashlib
import json
from pathlib import Path
import subprocess

def compute_hashes(path):
    hashes = {name: hashlib.new(name.lower()) for name in ('MD5', 'SHA1', 'SHA256')}
    with open(path, 'rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            for digest in hashes.values(): digest.update(chunk)
    return {name: digest.hexdigest() for name, digest in hashes.items()}

def ffprobe_metadata(path):
    try:
        result = subprocess.run(['ffprobe', '-v', 'error', '-show_format', '-show_streams',
                                 '-print_format', 'json', str(path)],
                                capture_output=True, check=True, text=True, timeout=20)
        return json.loads(result.stdout)
    except FileNotFoundError as error:
        raise RuntimeError('ffprobe is missing. Install FFmpeg and add its bin directory to PATH.') from error
    except subprocess.TimeoutExpired as error:
        raise RuntimeError('Metadata extraction timed out after 20 seconds.') from error
    except (subprocess.CalledProcessError, json.JSONDecodeError) as error:
        raise RuntimeError('The file could not be parsed as supported media.') from error

def extract_thumbnail(video_path, output_path):
    try:
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video_path), '-frames:v', '1',
                        '-y', str(output_path)], capture_output=True, check=True, timeout=20)
        return Path(output_path).read_bytes()
    except (OSError, subprocess.SubprocessError): return None
