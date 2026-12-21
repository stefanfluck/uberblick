"""Runs tests/e2e.html in a normal Edge window and prints the results.

    python tests/run.py [screenshot-folder]

Managed PCs often block remote debugging, so Playwright and Selenium cannot be relied on to
drive Edge. Instead the test page controls the app in an iframe and reports back to this server.
Standard library only. Close the Edge tab afterwards. Your own tasks are not touched: the pickers
are mocked with a private browser file system that belongs to http://127.0.0.1:8765.
"""
import base64, json, os, pathlib, re, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parent.parent
PORT, TIMEOUT = 8765, 240      # only a limit: with screenshots, a run can take more than 2 minutes
SHOTS = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
finished, results = threading.Event(), {}

MOCK = """<script>
// The real always-on-top window needs a human click and a top-level page; an iframe with its own document stands in.
Object.defineProperty(window, 'documentPictureInPicture', { value: { requestWindow: async ({ width, height }) => {
  const f = parent.document.createElement('iframe'); f.style.cssText = `width:${width}px;height:${height}px`; parent.document.body.append(f);
  const w = f.contentWindow; w.close = () => { w.dispatchEvent(new w.Event('pagehide')); f.remove(); };
  return w;
} } });
window.confirm = () => true; window.alert = () => {};
if (location.search.includes('fallback')) window.showOpenFilePicker = window.showDirectoryPicker = undefined;
else {
  const file = async create => (await navigator.storage.getDirectory()).getFileHandle('tasks.json', { create });
  window.showDirectoryPicker = () => navigator.storage.getDirectory();
  window.showOpenFilePicker = async () => [await file(false)];
}
</script>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, body=b'', code=200):
        self.send_response(code)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/app':
            html = (ROOT / 'uberblick.html').read_text('utf-8')
            self.reply(html.replace('<head>', '<head>' + MOCK, 1).encode())
        elif path == '/e2e':
            self.reply((ROOT / 'tests' / 'e2e.html').read_bytes())
        else:
            self.reply(b'not found', 404)

    def do_POST(self):
        body = self.rfile.read(int(self.headers['Content-Length']))
        shot = re.fullmatch(r'/shot/([a-z0-9-]+)', self.path)
        if shot and SHOTS:
            SHOTS.mkdir(parents=True, exist_ok=True)
            (SHOTS / f'{shot[1]}.png').write_bytes(base64.b64decode(body.split(b',', 1)[1]))
        elif self.path == '/result':
            results.update(json.loads(body))
        self.reply()
        if self.path == '/result':
            finished.set()

    def log_message(self, *args):
        pass


def edge():
    for var in ('ProgramFiles(x86)', 'ProgramFiles'):
        exe = pathlib.Path(os.environ.get(var, '')) / 'Microsoft/Edge/Application/msedge.exe'
        if exe.exists():
            return str(exe)
    sys.exit('Microsoft Edge not found.')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    server = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{PORT}/e2e' + ('?shots' if SHOTS else '')
    subprocess.Popen([edge(), '--new-window', url])
    ok = finished.wait(TIMEOUT)
    server.shutdown()
    if not ok:
        sys.exit(f'No result after {TIMEOUT} s. Is the Edge window open and visible?')
    for t in results['tests']:
        print(('PASS  ' if t['ok'] else 'FAIL  ') + t['name'] + ('' if t['ok'] else '\n      ' + t['error']))
    failed = [t for t in results['tests'] if not t['ok']]
    print(f"\n{len(results['tests']) - len(failed)} passed, {len(failed)} failed")
    for e in results['errors']:
        print('PAGE ERROR ', e)
    sys.exit(1 if failed or results['errors'] else 0)
