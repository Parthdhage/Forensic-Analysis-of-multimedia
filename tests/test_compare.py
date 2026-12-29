import unittest
from media_analysis import compare_reports

class CompareTests(unittest.TestCase):
    def test_match_and_metadata_difference(self):
        a = {"hashes": {"SHA256":"abc"}, "metadata":{"format":{"duration":1}}}
        b = {"hashes": {"SHA256":"abc"}, "metadata":{"format":{"duration":2}}}
        result = compare_reports(a,b)
        self.assertTrue(result["sha256_match"])
        self.assertIn("format", result["metadata_differences"])
    def test_missing_hash_is_unknown(self):
        self.assertIsNone(compare_reports({}, {})["sha256_match"])
