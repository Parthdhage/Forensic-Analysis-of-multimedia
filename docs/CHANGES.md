# Changes and explanation

The original file was indented at module level and could not compile. The UI now imports small functions from media_analysis.py. subprocess.run receives argument lists rather than shell commands and has a timeout so a bad media file cannot wait forever.

Hashing reads 1 MB at a time and updates three digests in one pass. TemporaryDirectory removes uploaded media and extracted previews on exit; the report and image bytes are prepared before that directory closes. These choices are simple resource management, not a forensic security certification.

Demonstrate a known WAV file, compare its SHA-256 with another hashing tool, then rename/corrupt a copy and show the metadata error. Explain that a changed hash proves different bytes, not why the bytes changed or who created them. This cleanup used coding-assistant help; run the example before explaining it.
