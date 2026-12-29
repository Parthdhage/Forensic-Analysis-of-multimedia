"""Run with: streamlit run forensic_media_analyzer.py"""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import tempfile
import streamlit as st
from media_analysis import compute_hashes, ffprobe_metadata, extract_thumbnail, compare_reports

st.set_page_config(page_title='Multimedia Metadata Inspector', layout='wide')
st.title('Multimedia Metadata Inspector')
st.write('Inspect media metadata, compute file hashes and export a JSON report. A learning tool, not a tamper detector or certified forensic workflow.')
st.caption('Files are processed by the computer hosting Streamlit. Temporary media and thumbnails are deleted after each analysis. Use local, non-sensitive sample files.')
uploaded = st.file_uploader('Choose audio or video (up to 50 MB)', type=['mp4','mkv','avi','mov','mp3','wav','aac','flac','m4a'])
if uploaded is not None:
    if uploaded.size > 50 * 1024 * 1024:
        st.error('Choose a file smaller than 50 MB.')
    else:
        # The context removes both files on success and on exceptions.
        with tempfile.TemporaryDirectory(prefix='media-inspector-') as temporary:
            path = Path(temporary) / ('upload' + Path(uploaded.name).suffix.lower())
            uploaded.seek(0)
            with path.open('wb') as output: shutil.copyfileobj(uploaded, output)
            hashes = compute_hashes(path)
            st.subheader('File hashes')
            st.json(hashes)
            st.caption('MD5 and SHA-1 are included for legacy comparisons. Use SHA-256 for an integrity record; a hash alone does not prove authenticity.')
            try:
                metadata = ffprobe_metadata(path)
                if 'format' in metadata: metadata['format']['filename'] = uploaded.name
                st.subheader('Container and streams')
                st.json(metadata)
                if any(stream.get('codec_type') == 'video' for stream in metadata.get('streams', [])):
                    thumbnail = extract_thumbnail(path, Path(temporary) / 'preview.jpg')
                    if thumbnail: st.image(thumbnail, caption='First decoded video frame')
                    else: st.warning('A preview could not be decoded. Metadata and hashes are still available.')
                report = {'filename': uploaded.name, 'size_bytes': uploaded.size,
                          'analysis_time_utc': datetime.now(timezone.utc).isoformat(),
                          'hashes': hashes, 'metadata': metadata,
                          'scope': 'Metadata inspection only; no tamper detection or chain-of-custody guarantee.'}
                st.download_button('Download JSON report', json.dumps(report, indent=2),
                                   file_name='media-report.json', mime='application/json')
            except RuntimeError as error: st.error(str(error))
else:
    st.info('Start with a short sample WAV or MP4 file. FFmpeg and ffprobe must be installed.')

st.divider()
st.subheader('Compare two exported reports')
st.caption('A SHA-256 match means the reported hashes match. It does not independently verify the files or authenticate the reports.')
report_a = st.file_uploader('First JSON report', type=['json'], key='report_a')
report_b = st.file_uploader('Second JSON report', type=['json'], key='report_b')
if report_a and report_b:
    try:
        if max(report_a.size, report_b.size) > 1024 * 1024:
            raise ValueError('Choose JSON reports up to 1 MB.')
        a, b = json.loads(report_a.getvalue()), json.loads(report_b.getvalue())
        if not isinstance(a, dict) or not isinstance(b, dict):
            raise ValueError('Reports must be JSON objects.')
        st.json(compare_reports(a, b))
    except (ValueError, AttributeError, TypeError):
        st.error('Invalid report format. Choose two exported JSON reports.')
