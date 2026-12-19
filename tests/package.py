"""Tests the zip and Setup.cmd. Run: python tests/package.py

Everything happens in a temporary folder; your desktop and Start menu are not touched.
"""
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import url2pathname

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'package'))
from build import build  # noqa: E402

READ = ("[Console]::OutputEncoding = [Text.Encoding]::UTF8; $s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK);"
        "@{ target = $s.TargetPath; args = $s.Arguments; icon = $s.IconLocation } | ConvertTo-Json")


def setup(folder, out):
    return subprocess.run(['cmd', '/d', '/c', '.\\Setup.cmd', str(out)], cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors='replace')


def shortcut(file):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', READ], env={**os.environ, 'LNK': str(file)}, capture_output=True, encoding='utf-8', check=True)
    return json.loads(r.stdout)


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp).resolve()
    file = build(tmp / 'Uberblick.zip')
    names = sorted(zipfile.ZipFile(file).namelist())
    assert names == ['Uberblick/Read me.txt', 'Uberblick/Setup.cmd', 'Uberblick/uberblick.html', 'Uberblick/uberblick.ico'], names
    print('PASS  the zip contains only the app files')

    for i, parent in enumerate(['plain', "OneDrive - Grüne Straße", "A & B (100%) #1, it's!"]):
        place, out = tmp / parent, tmp / f'out{i}'
        for d in ('Desktop', 'Start'):
            (out / d).mkdir(parents=True)
        zipfile.ZipFile(file).extractall(place)
        app = place / 'Uberblick'
        r = setup(app, out)
        assert r.returncode == 0, r.stdout + r.stderr
        for d in ('Desktop', 'Start'):
            s = shortcut(out / d / 'Uberblick.lnk')
            assert Path(s['target']).name in ('msedge.exe', 'chrome.exe') and Path(s['target']).exists(), s
            url = urlparse(s['args'].removeprefix('--app='))
            assert ' ' not in s['args'] and not url.fragment and not url.query, s
            assert Path(url2pathname(url.path)).samefile(app / 'uberblick.html'), (s, unquote(url.path))
            assert Path(s['icon'].removesuffix(',0')).samefile(app / 'uberblick.ico'), s
        print(f'PASS  both shortcuts work from "{parent}"')

    (app / 'uberblick.html').unlink()
    r = setup(app, out)
    assert r.returncode == 1 and 'Extract All' in r.stdout, r.stdout
    print('PASS  started without unzipping: explains what to do')
print('\nAll passed')
