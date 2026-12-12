import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from media_analysis import compute_hashes, ffprobe_metadata

class MediaTests(unittest.TestCase):
    def test_hashes_match_known_data_larger_than_one_chunk(self):
        data = b'abc' * 500_000
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'sample.bin'; path.write_bytes(data)
            actual = compute_hashes(path)
        self.assertEqual(actual['SHA256'], hashlib.sha256(data).hexdigest())
        self.assertEqual(actual['MD5'], hashlib.md5(data).hexdigest())

    def test_missing_ffprobe_has_actionable_error(self):
        with patch('media_analysis.subprocess.run', side_effect=FileNotFoundError):
            with self.assertRaisesRegex(RuntimeError, 'ffprobe is missing'): ffprobe_metadata('sample.wav')

    def test_timeout_is_reported(self):
        with patch('media_analysis.subprocess.run', side_effect=subprocess.TimeoutExpired('ffprobe', 20)):
            with self.assertRaisesRegex(RuntimeError, 'timed out'): ffprobe_metadata('sample.wav')

    def test_ffprobe_json_is_returned(self):
        result = subprocess.CompletedProcess([], 0, stdout=json.dumps({'streams': []}))
        with patch('media_analysis.subprocess.run', return_value=result):
            self.assertEqual(ffprobe_metadata('sample.wav'), {'streams': []})

if __name__ == '__main__': unittest.main()
