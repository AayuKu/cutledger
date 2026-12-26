"""Run with system Python and a staged Windows installation as the argument."""
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import CutLedger


class Sample:
    def GetProductName(self): return 'DaVinci Resolve'
    def GetVersionString(self): return '21.0.3'
    def GetVersion(self): return [21, 0, 3, 7, '']
    def GetCurrentPage(self): return 'edit'
    def GetProjectManager(self): return self
    def GetCurrentProject(self): return self
    def GetCurrentTimeline(self): return self
    def GetTimelineCount(self): return 1
    def GetTimelineByIndex(self, i): return self
    def GetName(self): return 'Menu sample'
    def GetUniqueId(self): return 'sample'
    def GetStartFrame(self): return 86400
    def GetEndFrame(self): return 86544
    def GetStartTimecode(self): return '01:00:00:00'
    def GetCurrentTimecode(self): return '01:00:00:00'
    def GetSetting(self, *args): return '24' if args else {'timelineFrameRate':'24'}
    def GetTrackCount(self, kind): return 0
    def GetMarkers(self): return {}


def check(root):
    real = subprocess.Popen
    paths = []
    dispatch = CutLedger.read_only(None)
    for op, args in [('shutdown', {}), ('save_project', {}), ('call', {'method':'SetCurrentTimeline'}),
                     ('call', {'method':'DeleteClips'}), ('call', {'method':'AddMarker'})]:
        try:
            dispatch(op, args)
        except PermissionError:
            continue
        raise AssertionError(op)

    class Worker:
        def __init__(self, args, cwd, env):
            assert Path(args[0]) == root / 'CutLedger.exe'
            assert env['DAVINCI_RESOLVE_BRIDGE'] == '1'
            path = Path(env['DAVINCI_RESOLVE_BRIDGE_CONFIG'])
            paths.append(path)
            assert json.loads(path.read_text())['port'] > 0
            self.env = env

        def wait(self):
            for action in ('detect', 'timeline'):
                with real([str(root/'runtime/python.exe'), '-B', '-X', 'utf8', 'app/workspace.py'],
                          cwd=root, env=dict(self.env, LOCALAPPDATA=str(paths[0].parent)),
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
                    out, err = child.communicate(json.dumps(dict(action=action)).encode(), timeout=60)
                    print(action, out.decode()[-300:], err.decode(errors='replace')[-500:])
                    assert 'Menu sample' in out.decode()

    with patch.object(CutLedger.subprocess, 'Popen', Worker):
        CutLedger.launch(Sample(), root)
    assert paths and not paths[0].exists()
    print('PASS: menu, read-only guard, detection, report and teardown')


if __name__ == '__main__':
    check(Path(sys.argv[1]).resolve())
