"""Stage from a trusted Python 3.12 installation and a clean Resolve MCP venv."""
import sys, shutil, hashlib, json
from pathlib import Path
from importlib import metadata
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from PIL import Image, ImageDraw

build, connector, ff = map(Path,sys.argv[1:])
repo=Path(__file__).resolve().parents[1]
root=build/'payload'
py=Path(sys.base_prefix)
rt=root/'runtime'
site=rt/'Lib/site-packages'
assert sys.version_info[:2]==(3,12)
assert hashlib.sha256((build/'tiny/model.bin').read_bytes()).hexdigest()=='dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1'
def copy(src,dest):
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not dest.exists() or dest.stat().st_mtime_ns!=src.stat().st_mtime_ns:
        shutil.copy2(src,dest)
ignore=shutil.ignore_patterns('__pycache__','*.pyc','site-packages','test','tests','idlelib','ensurepip','venv','direct_url.json')
for name in ['DLLs','Lib','tcl']:
    shutil.copytree(py/name,rt/name,ignore=ignore,dirs_exist_ok=True)
for name in ['python.exe','pythonw.exe','python3.dll','python312.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt']:
    copy(py/name,rt/name)
copy(py/'Lib/site-packages/sklearn/.libs/msvcp140.dll',rt/'msvcp140.dll')
(rt/'python312._pth').write_text('.\nLib\nDLLs\nLib\\site-packages\n..\\app\nimport site\n')
mcp_site=connector/'venv/Lib/site-packages'
packages={canonicalize_name(d.name):d for d in metadata.distributions(path=[str(mcp_site)]) if d.name!='pip'}
def include(name):
    key=canonicalize_name(name)
    if key in packages:return
    d=packages[key]=metadata.distribution(name)
    for spec in d.requires or []:
        r=Requirement(spec)
        if not r.marker or r.marker.evaluate({'extra':''}): include(r.name)
for package in ['opencv-python','numpy','faster-whisper']:include(package)
for key,d in packages.items():
    for f in d.files or []:
        if '..' in f.parts or '__pycache__' in f.parts or f.suffix=='.pyc' or f.name=='direct_url.json':continue
        copy(Path(d.locate_file(f)), site/f)
(root/'components.txt').write_text('\n'.join(f'{k}=={packages[k].version}' for k in sorted(packages)))
# Some OpenCV wheel manifests omit XML data installed alongside the extension.
cascade=Path('cv2/data/haarcascade_frontalface_default.xml')
copy(py/'Lib/site-packages'/cascade,site/cascade)
for f in (connector/'src').rglob('*.py'):copy(f,root/'resolve'/f.relative_to(connector))
copy(connector/'LICENSE',root/'resolve/LICENSE')
for n in ['ffmpeg.exe','ffprobe.exe','LICENSE','README.txt']:
    copy((ff/'bin' if n.endswith('.exe') else ff)/n,root/'bin'/n)
for n in ['model.bin','config.json','tokenizer.json','vocabulary.txt','README.md']:
    copy(build/'tiny'/n,root/'model'/n)
for n in 'models-dev-LICENSE.txt workspace.py studio.html desktop.py vision.py vision_ui.py capture.py render_check.py deep_review.py framing.py app.js review.js review.css edl.html index.html LICENSE README.md'.split():
    copy(repo/n,root/'app'/n)
sdk=build/'webview'
for name in ['Microsoft.Web.WebView2.Core.dll','Microsoft.Web.WebView2.WinForms.dll']:
    copy(sdk/'lib/net462'/name,root/name)
copy(sdk/'runtimes/win-x64/native/WebView2Loader.dll',root/'WebView2Loader.dll')
for name in ['LICENSE.txt','NOTICE.txt']:
    copy(sdk/name,root/('WebView2-'+name))
icon=Image.new('RGBA',(256,256))
draw=ImageDraw.Draw(icon)
draw.rounded_rectangle((0,0,255,255),radius=53,fill='#101318')
for i,c in enumerate(['#7cede0','#7cede0','#c1f9eb']):
    x=31+53*i
    draw.polygon([(x,188),(x+54,68),(x+87,68),(x+33,188)],fill=c)
icon.save(root/'cutledger.ico',sizes=[(i,i) for i in (16,24,32,48,64,128,256)])
print(len(packages),'packages')
