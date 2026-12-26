"""Stage a clean public payload separately from any private preview."""
from pathlib import Path
import sys, shutil, json, zipfile, hashlib, subprocess
build, connector = map(lambda v: Path(v).resolve(), sys.argv[1:])
repo=Path(__file__).resolve().parents[1]
root=build/'public'
root.mkdir(exist_ok=False)
site=root/'runtime/Lib/site-packages'
site.mkdir(parents=True)
def put(src,dest):
    dest=root/dest
    dest.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(src,dest)
def verify(file,sha):
    if hashlib.sha256(file.read_bytes()).hexdigest()!=sha:
        raise ValueError('Unexpected hash for '+file.name)
downloads=[]
def download(url,name,sha):
    if not url.startswith('https://') or "'" in url: raise ValueError(url)
    downloads.append("Page.Add('%s', '%s', '%s');"%(url,name,sha))
download('https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip','python.zip',
         '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3')
download('https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip','ffmpeg.zip',
         'b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd')
rows=json.loads((repo/'windows/wheels.lock').read_text())
for r in rows:
    if r['external']:
        download(r['url'],'wheel-'+r['id']+'.zip',r['hash'])
    else:
        wheel=build/'wheels'/r['url'].split('/')[-1]
        if not wheel.exists():
            wheel.parent.mkdir(exist_ok=True)
            subprocess.run(['curl.exe','-fsSL',r['url'],'-o',str(wheel)],check=True)
        verify(wheel,r['hash'])
        with zipfile.ZipFile(wheel) as z:
            if not any('licen' in n.lower() for n in z.namelist()):
                raise ValueError('Missing notice: '+wheel.name)
            z.extractall(site)
(build/'downloads.iss').write_text('\n'.join(downloads)+'\n')
verify(build/'tiny/model.bin','dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1')
for name in ['model.bin','vocabulary.txt','tokenizer.json','config.json','README.md']:
    put(build/'tiny'/name,'model/'+name)
put(repo/'windows/Whisper-LICENSE.txt','model/LICENSE.txt')
for src in (connector/'src').rglob('*.py'):
    put(src,Path('resolve')/src.relative_to(connector))
put(connector/'LICENSE','resolve/LICENSE')
for name in ['Microsoft.Web.WebView2.Core.dll','Microsoft.Web.WebView2.WinForms.dll']:
    put(build/'webview/lib/net462'/name,name)
put(build/'webview/runtimes/win-x64/native/WebView2Loader.dll','WebView2Loader.dll')
for name in ['LICENSE.txt','NOTICE.txt']:
    put(build/'webview'/name,'WebView2-'+name)
for name in 'workspace.py desktop.py capture.py render_check.py vision.py deep_review.py framing.py app.js review.js review.css studio.html index.html edl.html models-dev-LICENSE.txt LICENSE'.split():
    put(repo/name,'app/'+name)
put(repo/'windows/wheels.lock','wheels.lock')
put(repo/'windows/THIRD-PARTY.md','THIRD-PARTY.md')
put(repo/'windows/CutLedger.ico','cutledger.ico')
