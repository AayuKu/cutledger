"""CutLedger Resolve menu launcher. Runs inside Resolve's Python script host."""
import importlib.util
import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
import threading


def load(folder, name):
    spec = importlib.util.spec_from_file_location(name, folder / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_only(operations):
    def dispatch(operation, arguments):
        if operation in ('health', 'list_methods', 'release_handles', 'get_attribute'):
            return operations.dispatch(operation, arguments)
        if operation == 'call' and str(arguments.get('method', '')).startswith(('Get', 'Is')):
            return operations.dispatch(operation, arguments)
        raise PermissionError('CutLedger only reads timeline information.')
    return dispatch


def launch(app, root):
    utils = root / 'resolve' / 'src' / 'utils'
    transport = load(utils, 'resolve_bridge')
    ops = load(utils, 'resolve_bridge_ops')
    surface = ops.ResolveOperations(app, media_roots=[str(root)], output_roots=[str(root)])
    config = dict(host='127.0.0.1', port=0, token=secrets.token_urlsafe(32),
                  auth_clock_skew_seconds=60)
    bridge = transport.Bridge(app, config, read_only(surface)).start()
    session = tempfile.TemporaryDirectory(prefix='CutLedger-')
    try:
        config['port'] = bridge.port
        path = Path(session.name) / 'bridge.json'
        path.write_text(json.dumps(config), encoding='utf8')
        env = dict(os.environ, DAVINCI_RESOLVE_BRIDGE='1',
                   DAVINCI_RESOLVE_BRIDGE_CONFIG=str(path))
        child = subprocess.Popen([str(root / 'CutLedger.exe')], cwd=str(root), env=env)
    except Exception:
        bridge.stop()
        session.cleanup()
        raise

    def wait():
        try:
            child.wait()
        finally:
            bridge.stop()
            session.cleanup()

    # A separate script host must stay alive. Never block Resolve's own UI thread.
    if transport._host_model()['blocking_required']:
        wait()
    else:
        threading.Thread(target=wait, daemon=True).start()


def main():
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\CutLedger\Resolve') as key:
        root = Path(winreg.QueryValueEx(key, 'InstallDir')[0])
    app = globals().get('resolve')
    if app is None:
        app = bmd.scriptapp('Resolve')
    launch(app, root)


if globals().get('resolve') is not None or 'bmd' in globals() or __name__ == '__main__':
    try:
        main()
    except Exception as error:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, 'Could not start CutLedger. Try reinstalling it.\n' +
                                        str(error), 'CutLedger', 16)
