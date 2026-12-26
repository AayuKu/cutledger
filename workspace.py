"""One request per process. Only the desktop host can supply local paths."""
import asyncio
from datetime import datetime
import json
import os
from pathlib import Path
import sys
from uuid import uuid4

from capture import capture
from desktop import standalone, save
from render_check import scan, report
from vision import Gateway, ReviewError, ReportWriter, review

ROOT = Path(__file__).resolve().parent
REPORTS = Path(os.environ.get('LOCALAPPDATA', Path.home()))/'CutLedger'/'Reports'


def emit(**event):
    print(json.dumps(event), flush=True)


def recent(folder):
    result = []
    for path in sorted(folder.glob('*.meta'), reverse=True):
        try:
            info = json.loads(path.read_text(encoding='utf8'))
            page = path.with_suffix('.html')
            if page.is_file():
                result.append(dict(title=info['title'], kind=info['kind'],
                                   date=info['date'], url=page.as_uri()))
        except (KeyError, ValueError, TypeError, OSError):
            continue
        if len(result) == 50:
            break
    return result


def execute(req, folder=REPORTS):
    action = req['action']
    if action == 'history':
        return dict(history=recent(folder))
    if action == 'models':
        return dict(models=Gateway(req['gateway'],req['key']).models())
    if action in ('detect','timeline'):
        server = ROOT.parent/'resolve/src/server.py'
        try:
            data = asyncio.run(capture(server, detect=action=='detect'))
            title = data.get('name') if action=='detect' else data['title']
            if not title:
                raise ValueError()
        except Exception:
            raise ReviewError('Open a timeline, then choose Workspace → Scripts → CutLedger in Resolve. Restart Resolve if the script is missing.') from None
        if action=='detect':
            return dict(active=title)
    elif action in ('scan','ai'):
        video = Path(req['video']).resolve(strict=True)
        title = video.name
    else:
        raise ValueError('Unsupported request')
    folder.mkdir(parents=True,exist_ok=True)
    now = datetime.now()
    target = folder/(now.strftime('%Y%m%d-%H%M%S-%f-')+action+'-'+uuid4().hex[:8]+'.html')
    info = dict(title=title, kind=action, date=now.strftime('%d %b %Y, %H:%M'))
    if action == 'timeline':
        save(target.with_suffix('.json'), json.dumps(data,ensure_ascii=False,allow_nan=False))
        compact = """<style>
        header,details{display:none}main{padding:14px 0}body{padding:0 3%}
        #map{padding:6px;margin-top:10px}.lane{margin:2px 0}.rail{height:21px}
        #legend{margin:6px 0 12px}h1{font-size:26px}#filters{margin:9px 0;gap:8px}
        #filters input,#filters select,nav button{padding:6px 9px}th,td{padding:9px 6px}
        .time{white-space:nowrap}#search{width:154px}#limit{width:58px}#count{font-size:11px}
        </style>"""
        save(target, standalone(data).replace('</head>',compact+'</head>'))
    elif action == 'scan':
        page = report(video, scan(video))
        # Only link the local file in the embedded view. The saved page stays portable.
        save(target, page)
    else:
        client = Gateway(req['gateway'], req['key'])
        if req['model'] not in client.models():
            raise ReviewError('This model is no longer ready. Refresh models and try again.')
        writer = ReportWriter(target)
        def progress(message):
            emit(progress=message)
        if req['amount']=='Deep':
            from deep_review import deep_review
            result = deep_review(client, req['model'], video, req['style'], req.get('snapshot'),
                                 progress, writer, speech=req.get('speech',False))
        else:
            result = review(client, req['model'], video, int(req['amount']), progress, writer)
        if not target.exists():
            writer(result)
    save(target.with_suffix('.meta'), json.dumps(info))
    return dict(url=target.as_uri(), history=recent(folder), title=title,
                video=video.as_uri() if action=='scan' else None)


if __name__ == '__main__':
    try:
        emit(**execute(json.loads(sys.stdin.readline())))
    except ReviewError as exc:
        emit(error=str(exc))
    except Exception:
        emit(error='Review failed. Check that the file plays, the report folder is writable and there is enough disk space.')
