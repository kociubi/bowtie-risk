"""Shared settings for the browser tests.

APP_URL  URL of the app under test (index.html at the repo root, or BOWTIE_APP).
DTREE_URL URL of the decision tree page (decision-tree.html, or DTREE_APP).
TABLETOP_URL URL of the tabletop planner (tabletop.html, or TABLETOP_APP).
LOCAL_BASE  the local test server's address (http://127.0.0.1:port/), or '' when the pages are opened as file:// URLs.
CHROME   launch options for Playwright's Chromium. Set CHROME_PATH to use a specific browser binary.
out(name) path for screenshots, PDFs and other test output (tests/out/, git-ignored).

The pages are served over http://127.0.0.1 from a throwaway local server for the run. Headless Chromium sometimes loses
localStorage writes when moving between file:// pages (about 5% of navigations measured; 0 of 80 over http), which made the
tests that move between pages pass only some of the time. Set RS_TEST_FILE=1 to open the pages as file:// URLs instead, as
people open them; expect an occasional failure in the tests that change pages. The same happens when BOWTIE_APP, DTREE_APP
or TABLETOP_APP point outside the repository.
"""
import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = pathlib.Path(os.environ.get('BOWTIE_APP', ROOT / 'index.html')).resolve()
DTREE = pathlib.Path(os.environ.get('DTREE_APP', ROOT / 'decision-tree.html')).resolve()
TABLETOP = pathlib.Path(os.environ.get('TABLETOP_APP', ROOT / 'tabletop.html')).resolve()

def _serve():
    """Start the local server (it runs until the test process exits) and return its base URL."""
    import functools, http.server, threading
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/' % srv.server_address[1]

LOCAL_BASE = ''
if not os.environ.get('RS_TEST_FILE') and all(p.is_relative_to(ROOT) for p in (APP, DTREE, TABLETOP)):
    LOCAL_BASE = _serve()
    APP_URL, DTREE_URL, TABLETOP_URL = (LOCAL_BASE + p.relative_to(ROOT).as_posix() for p in (APP, DTREE, TABLETOP))
else:
    APP_URL, DTREE_URL, TABLETOP_URL = APP.as_uri(), DTREE.as_uri(), TABLETOP.as_uri()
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
