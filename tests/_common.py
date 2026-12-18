"""Shared settings for the browser tests.

APP_URL  URL (http://127.0.0.1 by default, file:// with FILE_URLS=1) of the app under test (index.html at the repo root, or BOWTIE_APP).
DTREE_URL file:// URL of the decision tree page (decision-tree.html, or DTREE_APP).
TABLETOP_URL file:// URL of the tabletop planner (tabletop.html, or TABLETOP_APP).
CHROME   launch options for Playwright's Chromium. Set CHROME_PATH to use a specific browser binary.
out(name) path for screenshots, PDFs and other test output (tests/out/, git-ignored).
"""
import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = pathlib.Path(os.environ.get('BOWTIE_APP', ROOT / 'index.html')).resolve()
# The pages are served over http://127.0.0.1 by default: in headless Chromium, localStorage written on one file:// page is often not yet
# visible to the next file:// page (flaky). FILE_URLS=1 runs the tests on file:// URLs, the way the app is normally opened.
_base = ''
if not os.environ.get('FILE_URLS'):
    import http.server, functools, threading
    class _Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    _srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(_Q, directory=str(ROOT)))
    threading.Thread(target=_srv.serve_forever, daemon=True).start()
    _base = 'http://127.0.0.1:%d/' % _srv.server_address[1]
    _uri = lambda p: _base + p.name
else:
    _uri = lambda p: p.as_uri()
LOCAL_URLS = ('file:', 'data:', 'blob:') + ((_base,) if not os.environ.get('FILE_URLS') else ())  # what is not a network request
APP_URL = _uri(APP)
DTREE = pathlib.Path(os.environ.get('DTREE_APP', ROOT / 'decision-tree.html')).resolve()
DTREE_URL = _uri(DTREE)
TABLETOP = pathlib.Path(os.environ.get('TABLETOP_APP', ROOT / 'tabletop.html')).resolve()
TABLETOP_URL = _uri(TABLETOP)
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
