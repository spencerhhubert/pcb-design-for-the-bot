"""Where KiCad is on this computer, and running its command line tool.

Set KICAD_CLI, KICAD_SYMBOLS and KICAD_FOOTPRINTS when KiCad is not in its usual place."""
import contextlib
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

try:
    import fcntl
except ImportError:      # Windows: run one kicad-cli at a time yourself
    fcntl = None

SHARES = ['/usr/share/kicad', '/usr/local/share/kicad', '/Applications/KiCad/KiCad.app/Contents/SharedSupport',
          'C:/Program Files/KiCad/10.0/share/kicad']
CLIS = ['/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli', 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe']


def _library(variable, folder):
    if os.environ.get(variable):
        return Path(os.environ[variable])
    return next((Path(share) / folder for share in SHARES if (Path(share) / folder).is_dir()), Path(SHARES[0]) / folder)


KICAD_SYMBOLS = _library('KICAD_SYMBOLS', 'symbols')
KICAD_FOOTPRINTS = _library('KICAD_FOOTPRINTS', 'footprints')
KICAD_CLI = (os.environ.get('KICAD_CLI') or shutil.which('kicad-cli')
             or next((path for path in CLIS if Path(path).exists()), 'kicad-cli'))


@contextlib.contextmanager
def _oneAtATime():
    """KiCad's command line tools share one instance lock on a computer, so two at once can collide: queue here."""
    if fcntl is None:
        yield
        return
    with open(Path(tempfile.gettempdir()) / 'boardgen-kicad-cli.lock', 'w') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def kicadCli(args, cwd, check=True):
    """Run kicad-cli with ARGS in CWD. With CHECK, a failure ends the program with what KiCad said."""
    with _oneAtATime():
        result = subprocess.run([KICAD_CLI] + [str(a) for a in args], cwd=cwd, capture_output=True, text=True)
    if check and result.returncode:
        raise SystemExit(f'kicad-cli {" ".join(str(a) for a in args)} failed:\n{result.stdout}{result.stderr}')
    return result
