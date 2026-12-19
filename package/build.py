"""Creates dist/Uberblick.zip, the file to pass on. Run: python package/build.py

Only the files listed here go in, so your own tasks can't end up in the zip.
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIP = ROOT / 'dist' / 'Uberblick.zip'
FILES = ['uberblick.html', 'uberblick.ico', 'package/Setup.cmd', 'package/Read me.txt']


def build(target=ZIP):
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in FILES:
            file = ROOT / name
            content = file.read_bytes()
            if file.suffix in ('.cmd', '.txt'):        # Windows line endings; cmd needs them
                content = content.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
            z.writestr('Uberblick/' + file.name, content)
    return target


if __name__ == '__main__':
    print(f'{build()} ({ZIP.stat().st_size // 1024} kB)')
