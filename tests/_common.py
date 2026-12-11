"""Shared settings for the browser tests.

APP_URL  file:// URL of the app under test (index.html at the repo root, or BOWTIE_APP).
CHROME   launch options for Playwright's Chromium. Set CHROME_PATH to use a specific browser binary.
out(name) path for screenshots, PDFs and other test output (tests/out/, git-ignored).
"""
import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = pathlib.Path(os.environ.get('BOWTIE_APP', ROOT / 'index.html')).resolve()
APP_URL = APP.as_uri()
CHROME = {'args': ['--no-sandbox']}
if os.environ.get('CHROME_PATH'):
    CHROME['executable_path'] = os.environ['CHROME_PATH']
OUT = ROOT / 'tests' / 'out'
OUT.mkdir(exist_ok=True)
def out(name):
    return str(OUT / name)
