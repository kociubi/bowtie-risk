"""Shared settings for the browser tests.

APP_URL  file:// URL of the app under test (index.html at the repo root, or BOWTIE_APP).
DTREE_URL file:// URL of the decision tree page (decision-tree.html, or DTREE_APP).
TABLETOP_URL file:// URL of the tabletop planner (tabletop.html, or TABLETOP_APP).
CHROME   launch options for Playwright's Chromium. Set CHROME_PATH to use a specific browser binary.
out(name) path for screenshots, PDFs and other test output (tests/out/, git-ignored).
"""
import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = pathlib.Path(os.environ.get('BOWTIE_APP', ROOT / 'index.html')).resolve()
APP_URL = APP.as_uri()
DTREE = pathlib.Path(os.environ.get('DTREE_APP', ROOT / 'decision-tree.html')).resolve()
DTREE_URL = DTREE.as_uri()
TABLETOP = pathlib.Path(os.environ.get('TABLETOP_APP', ROOT / 'tabletop.html')).resolve()
TABLETOP_URL = TABLETOP.as_uri()
CHROME = {'args': ['--no-sandbox']}
if os.environ.get('CHROME_PATH'):
    CHROME['executable_path'] = os.environ['CHROME_PATH']
OUT = ROOT / 'tests' / 'out'
OUT.mkdir(exist_ok=True)
def out(name):
    return str(OUT / name)

# Turn off the File System Access API so Save falls back to a download that Playwright can catch
# (Chromium has the API; its native file pickers cannot be driven in headless tests).
NO_FS_API = "window.showSaveFilePicker = undefined; window.showOpenFilePicker = undefined; try { sessionStorage.setItem('risk-studio.dlNote', '1'); } catch (e) {}"  # skip the one-time download note

# The pages open blank when nothing is saved. Tests that expect the samples (the ransomware bowtie and tree, the MDMS
# exercise) add this init script, which sets localStorage riskstudio.start = 'sample' unless the test set it already.
SAMPLE = "try { if (!localStorage.getItem('riskstudio.start')) localStorage.setItem('riskstudio.start', 'sample'); } catch (e) {}"
