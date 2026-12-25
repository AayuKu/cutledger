"""Export the active timeline through a trusted local DaVinci Resolve MCP server."""
import argparse
import asyncio
import json
import os
from pathlib import Path
import sys


def normalize(data, rate, notes):
    ids = {}
    clips = []
    for kind, prefix in [('video', 'V'), ('audio', 'A')]:
        for track in data['tracks'].get(kind, {}).get('tracks', []):
            for item in track['items']:
                key = item.get('file_path') or item.get('media_pool_item_id')
                status = str(item.get('media_status', '')).lower()
                state = ('missing' if item.get('file_exists') is False or status in
                         ('offline', 'missing') else 'present' if item.get('file_exists')
                         is True else 'unknown')
                # Resolve reports file_exists=False for native titles without media.
                if (kind == 'video' and not key and item['name'].strip() == 'Text+'
                        and status not in ('offline', 'missing')):
                    state = 'generated'
                clips.append(dict(track=prefix + str(track['track_index']),
                                  name=item['name'].replace('\\', '/').split('/')[-1],
                                  start=item['start'], end=item['end'],
                                  source=ids.setdefault(key, len(ids)+1) if key else None,
                                  first=item.get('source_start'), out=item.get('source_end'),
                                  rate=item.get('source_fps'), state=state))
    return dict(version=1, title=data['name'], fps=float(rate),
                start=data['start_frame'], end=data['end_frame'],
                timecode=data['start_timecode'], clips=clips,
                markers=[dict(offset=int(float(k)), name=v.get('name', ''),
                              note=v.get('note', '')) for k, v in notes.items()])


async def capture(server, detect=False):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    env = dict(os.environ, DAVINCI_RESOLVE_MCP_UPDATE_MODE='never',
               DAVINCI_RESOLVE_MCP_UPDATE_CHECK='0', PYTHONUTF8='1')
    params = StdioServerParameters(command=sys.executable, args=['-B',str(server)],
                                   cwd=str(server.parent.parent), env=env)
    async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as s:
        await s.initialize()

        async def read(action, args=None, tool='timeline'):
            result = await s.call_tool(tool, {'action': action, 'params': args or {}})
            if result.isError:
                raise RuntimeError('Resolve read failed: ' + action)
            return json.loads(result.content[0].text)

        if detect:
            return await read('get_current')
        data = await read('probe_timeline_structure')
        rate = await read('get_setting', {'name': 'timelineFrameRate'})
        notes = await read('get_all', tool='timeline_markers')
        current = await read('get_current')
        if current['id'] != data['id']:
            raise RuntimeError('Timeline changed during capture. Retry.')
        return normalize(data, rate['settings'], notes['markers'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('server', type=Path, help='Trusted MCP src/server.py')
    parser.add_argument('output', type=Path, help='New private .json file')
    a = parser.parse_args()
    if a.output.suffix.lower() != '.json' or a.output.exists():
        parser.error('Choose a new .json filename')
    snapshot = asyncio.run(capture(a.server.resolve(strict=True)))
    with a.output.open('x', encoding='utf-8') as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2, allow_nan=False)
    print(len(snapshot['clips']), 'items captured')
