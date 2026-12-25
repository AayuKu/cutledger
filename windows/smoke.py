import sys,os,asyncio
from pathlib import Path
import desktop,vision,deep_review,render_check,tkinter as tk
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import cv2
assert not cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml').empty()
root=Path(sys.prefix).parent
assert all(Path(s).is_relative_to(root) for s in sys.path)
from tempfile import TemporaryDirectory
import subprocess
temp=TemporaryDirectory()
video=Path(temp.name)/'sample clip.mp4'
subprocess.run([render_check.binary('ffmpeg'),'-loglevel','error','-nostdin',
    '-f','lavfi','-i','testsrc2=size=320x240:rate=24:duration=1',
    '-f','lavfi','-i','color=black:size=320x240:rate=24:duration=1',
    '-f','lavfi','-i','sine=frequency=660:duration=1',
    '-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a]apad=pad_dur=1[a]',
    '-map','[v]','-map','[a]','-c:v','libx264','-c:a','aac',str(video)],check=True)
found=render_check.scan(video)
print('Scan',found)
assert {'Near black','Freeze','Silence'} <= {f[1] for f in found}
video.with_suffix('.html').write_text(render_check.report(video,found),encoding='utf8')
assert len(vision.samples(video,9)[0][1]) == 9
print('Local audio',deep_review.audio_metrics(video,24,[12],True))
async def check():
 server=root/'resolve/src/server.py'
 env=dict(os.environ,DAVINCI_RESOLVE_MCP_UPDATE_MODE='never',DAVINCI_RESOLVE_MCP_UPDATE_CHECK='0',PYTHONUTF8='1')
 params=StdioServerParameters(command=sys.executable,args=['-B',str(server)],cwd=str(server.parent.parent),env=env)
 async with stdio_client(params) as (r,w),ClientSession(r,w) as session:
    await session.initialize()
    names=[x.name for x in (await session.list_tools()).tools]
    assert 'timeline' in names and 'timeline_markers' in names
    print('MCP discovery',len(names))
asyncio.run(check())
win=tk.Tk()
win.withdraw()
win.iconbitmap(str(root/'cutledger.ico'))
desktop.open_review(win)
win.update_idletasks()
win.destroy()
temp.cleanup()
print('PASS')
