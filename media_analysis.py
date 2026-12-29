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
        result = subprocess.run(['ffprobe', '-v', 'error', '-protocol_whitelist', 'file,pipe', '-show_format', '-show_streams',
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
        subprocess.run(['ffmpeg', '-v', 'error', '-protocol_whitelist', 'file,pipe', '-i', str(video_path), '-frames:v', '1',
                        '-y', str(output_path)], capture_output=True, check=True, timeout=20)
        return Path(output_path).read_bytes()
    except (OSError, subprocess.SubprocessError): return None

def compare_reports(first, second):
    """Report byte identity and metadata differences; never infer authorship."""
    hashes_equal = first.get("hashes", {}).get("SHA256") == second.get("hashes", {}).get("SHA256")
    hashes_present = bool(first.get("hashes", {}).get("SHA256") and second.get("hashes", {}).get("SHA256"))
    first_meta, second_meta = first.get("metadata", {}), second.get("metadata", {})
    fields = sorted(set(first_meta) | set(second_meta))
    differences = {key: {"first": first_meta.get(key), "second": second_meta.get(key)}
                   for key in fields if first_meta.get(key) != second_meta.get(key)}
    return {"sha256_match": hashes_equal if hashes_present else None,
            "metadata_differences": differences}
