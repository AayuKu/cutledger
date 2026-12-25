"""Scan one local render, producing an offline, seekable review page."""
import argparse
import html
import json
from pathlib import Path
import re
import subprocess
import sys


def binary(name):
    runtime = Path(sys.prefix)
    if (runtime/'python312._pth').exists():
        return str(runtime.parent/'bin'/(name+'.exe'))
    return name



def detect(log, duration, has_audio):
    results = []
    active = {}

    def add(kind, start, end):
        results.append((max(0, start), kind, min(duration, max(start, end))))

    if not has_audio:
        add('No audio stream', 0, duration)
    for line in log:
        if not line.startswith('[Parsed_'):
            continue
        black = re.search(r'black_start:([\d.]+) black_end:([\d.]+)', line)
        if black:
            add('Near black', *map(float, black.groups()))
        event = re.search(r'(silence|freeze)_(start|end):\s*([\d.]+)', line)
        if event:
            kind, edge, value = event.groups()
            if edge == 'start':
                active[kind] = float(value)
            elif kind in active:
                add(kind.title(), active.pop(kind), float(value))
    for kind, start in active.items():
        add(kind.title(), start, duration)
    return sorted(results)


def scan(path):
    src = str(path.resolve(strict=True))
    probe = subprocess.check_output([
        binary('ffprobe'), '-v', 'error', '-protocol_whitelist', 'file',
        '-show_entries', 'format=duration:stream=codec_type', '-of', 'json', src], creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    info = json.loads(probe)
    kinds = [s.get('codec_type') for s in info['streams']]
    if 'video' not in kinds:
        raise ValueError('Choose a video render.')
    duration = float(info['format']['duration'])
    args = [binary('ffmpeg'), '-nostdin', '-hide_banner', '-nostats', '-xerror',
            '-protocol_whitelist', 'file', '-i', src, '-map', '0:v:0',
            '-vf', 'setpts=PTS-STARTPTS,blackdetect=d=0:pic_th=0.98:pix_th=0.10,freezedetect=n=-60dB:d=0.5']
    if 'audio' in kinds:
        args.extend(['-map', '0:a:0', '-af', 'asetpts=PTS-STARTPTS,silencedetect=n=-50dB:d=0.5'])
    args.extend(['-f', 'null', '-'])
    with subprocess.Popen(args, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0), stderr=subprocess.PIPE, text=True, errors='replace') as proc:
        results = detect(proc.stderr, duration, 'audio' in kinds)
        if proc.wait():
            raise RuntimeError('Decode failed. Check the file and FFmpeg filter support.')
    return results


def report(path, results):
    rows = ''.join(f'<tr><td><button data-at="{start}">{start:.3f} s</button></td>'
                   f'<td>{kind}</td><td>{end:.3f} s</td></tr>' for start, kind, end in results)
    return '''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CutLedger • Render check</title>
<style>body{background:#101318;color:#edf1fa;max-width:940px;margin:5% auto;padding:0 4%;font:16px system-ui}
b,button{color:#7cede0}video{width:100%;max-height:44vh;background:black}td,th{border-bottom:1px solid #343842;padding:10px;text-align:left}
table{width:100%}button{background:#1c222c;border:1px solid #394250;border-radius:6px;padding:8px;cursor:pointer}
p{color:#bbc5d3}h1{overflow-wrap:anywhere}</style>
<b>/// CutLedger　 /　 Render check</b><h1>''' + html.escape(path.name) + '''</h1>
<p>Choose the same video for local playback. Click a start time to jump 0.25 seconds before the flag.</p>
<input id="pick" type="file" accept="video/*"><p id="status" role="status"></p>
<video id="player" controls></video>
<h2>''' + str(len(results)) + ''' review flags</h2>
<p>Approximate elapsed seconds for the first video and audio streams, each measured from its own start. Intentional fades, stills and pauses can trigger flags.</p>
<table><tr><th>Start</th><th>Check</th><th>End</th></tr>''' + rows + '''</table>
<p>Near black at 98% dark pixels · Freeze at −60 dB for 0.5 s · Silence at −50 dB for 0.5 s. Check playback even if no flags appear.</p>
<script>
const video=document.querySelector('video'), msg=document.querySelector('#status')
if(location.hash.startsWith('#play=')){
  const link=decodeURIComponent(location.hash.slice(6))
  if(/^file:[/][/][/][a-z]:[/]/i.test(link)){
    document.body.style.margin='16px auto'
    video.style.maxHeight='32vh'
    video.src=link
    msg.textContent='Loading…'
    document.querySelector('p').textContent='Click a start time to jump just before the flag.'
    document.querySelector('#pick').hidden=true
  }
}
document.querySelector('#pick').onchange=e=>{
  const f=e.target.files[0]
  if(!f)return
  if(video.src)URL.revokeObjectURL(video.src)
  msg.textContent=f.name===document.querySelector('h1').textContent?'Loading…':'Filename differs. Verify your selection.'
  video.src=URL.createObjectURL(f)
}
video.onloadedmetadata=()=>{if(msg.textContent==='Loading…')msg.textContent='Ready'}
video.onerror=()=>msg.textContent='This browser cannot play the file. Use the times in your editor.'
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{
  if(!video.readyState){msg.textContent='Choose a playable video first.';return}
  video.currentTime=Math.max(0,Number(b.dataset.at)-.25)
  video.scrollIntoView({block:'center'})
})
</script></html>'''


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('video', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    if args.output.suffix.lower() != '.html' or args.output.exists():
        cli.error('Choose a new .html output filename.')
    flags = scan(args.video)
    with args.output.open('x', encoding='utf-8') as out:
        out.write(report(args.video, flags))
    print(len(flags), 'review flags')
