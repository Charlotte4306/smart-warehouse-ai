"""Reuse the supplied replay page for custom maps; keep web/ and core/ intact."""
import argparse
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import urlparse

from core.runner import load_agent
from web.server import Handler as OriginalHandler
from .evaluate_custom import ROOT, read_maps, run_custom, summarize


class Handler(OriginalHandler):
    maps = {}

    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/api/config':
            return self.send_json(dict(maps=self.maps, agent_file=str(self.agent_file)))
        if path != '/':
            return self.send_json({'error': 'Not found'}, 404)
        html = (ROOT / 'web/index.html').read_text(encoding='utf-8')
        # Adapt a served copy only: rectangular grids, custom default, replay state.
        html = html.replace("$('map').value='warehouse_a'", "$('map').value=Object.keys(maps)[0]")
        html = html.replace("let chosen=$('map').value==='all'?Object.keys(maps)[0]:$('map').value;",
                            "let chosen=result?.map||($('map').value==='all'?Object.keys(maps)[0]:$('map').value);")
        html = html.replace('div.replaceChildren();',
                            "div.style.aspectRatio=`${cells[0].length}/${cells.length}`;div.replaceChildren();")
        html = html.replace("async function call(endpoint){stop();",
                            "async function call(endpoint){stop();$('map').disabled=true;")
        html = html.replace("else{$('success').textContent=", "else{result=null;$('success').textContent=")
        html = html.replace("finally{['run','eval'].forEach(x=>$(x).disabled=false)}",
                            "finally{$('map').disabled=false;$('eval').disabled=false;$('run').disabled=$('map').value==='all'}")
        html = html.replace('Chạy agent.py với thuật toán tự chọn',
                            'Bản đồ bổ sung: chạy agent với slip tùy chọn')
        html = html.replace('cả ba bản đồ', 'tất cả bản đồ bổ sung')
        html = html.replace('Seed ${x.seed}:', '${x.map} — Seed ${x.seed}:')
        content = html.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        try:
            route = urlparse(self.path).path
            if route not in ('/api/run', '/api/evaluate'):
                return self.send_json({'error': 'Not found'}, 404)
            length = int(self.headers.get('Content-Length', 0))
            if not 1 <= length <= 10000:
                raise ValueError('Invalid request size')
            payload = json.loads(self.rfile.read(length))
            name = payload.get('map', next(iter(self.maps)))
            slip = float(payload.get('slip', 0.2))
            seed = int(payload.get('seed', 0))
            if not 0 <= slip <= 1 or not 0 <= seed < 10000000:
                raise ValueError('Invalid simulation parameters')
            if name != 'all' and name not in self.maps:
                raise ValueError('Unknown map')
            cls = load_agent(self.agent_file)
            if route == '/api/run':
                if name == 'all':
                    raise ValueError('Choose a single map to replay')
                result = run_custom(cls, name, self.maps[name], seed, slip, capture=True)
            else:
                count = int(payload.get('seeds', 10))
                if not 1 <= count <= 50:
                    raise ValueError('Number of seeds must be 1..50')
                names = list(self.maps) if name == 'all' else [name]
                result = summarize([run_custom(cls, n, self.maps[n], s, slip)
                                    for n in names for s in range(count)])
            self.send_json(result)
        except Exception as exc:
            self.send_json({'error': f'{type(exc).__name__}: {exc}'}, 400)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--agent', default='team/agents/agent3.py')
    parser.add_argument('--map-dir', default='team/maps')
    parser.add_argument('--port', type=int, default=8766)
    args = parser.parse_args()
    Handler.maps = read_maps(args.map_dir)
    Handler.agent_file = Path(args.agent).resolve()
    if not Handler.agent_file.is_file():
        parser.error('Agent file not found')
    server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    print(f'Custom maps replay: http://127.0.0.1:{args.port}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
