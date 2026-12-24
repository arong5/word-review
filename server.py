# -*- coding: utf-8 -*-
"""单词复习网页的本地服务：静态文件 + 记录接口
运行:  python server.py  (默认 http://127.0.0.1:8765)
把网页上的“今日记录”写进同目录的 records/ 文件夹，方便每天翻看。
"""
import json, os, csv, datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
REC_DIR = os.path.join(ROOT, 'records')
FIELDS = ['date','updatedAt','words','match_done','match_total','match_wrong','match_seconds',
          'cloze_right','cloze_total','reading_right','reading_total','wrong_count']


def flatten(data):
    m = data.get('match') or {}
    c = data.get('cloze') or {}
    r = data.get('reading') or {}
    wrong = len(m.get('wrongItems') or []) + len(c.get('wrongItems') or []) + len(r.get('wrongItems') or [])
    return {
        'date': data.get('date') or datetime.date.today().isoformat(),
        'updatedAt': data.get('updatedAt', ''),
        'words': data.get('words', 0),
        'match_done': m.get('done', 0), 'match_total': m.get('total', 0),
        'match_wrong': m.get('wrong', 0), 'match_seconds': m.get('seconds', 0),
        'cloze_right': c.get('right', 0), 'cloze_total': c.get('total', 0),
        'reading_right': r.get('right', 0), 'reading_total': r.get('total', 0),
        'wrong_count': wrong,
    }


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def do_POST(self):
        if self.path.rstrip('/') not in ('/api/record', '/api/record/save'):
            self.send_error(404, 'not found')
            return
        try:
            n = int(self.headers.get('Content-Length') or 0)
            data = json.loads(self.rfile.read(n).decode('utf-8'))
        except Exception as exc:
            self.send_error(400, 'bad json: %s' % exc)
            return
        os.makedirs(REC_DIR, exist_ok=True)
        day = (data.get('date') or datetime.date.today().isoformat())[:10]
        path = os.path.join(REC_DIR, day + '.json')
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        rows = {}
        csv_path = os.path.join(REC_DIR, 'all-records.csv')
        if os.path.exists(csv_path):
            try:
                with open(csv_path, newline='', encoding='utf-8-sig') as f:
                    for row in csv.DictReader(f):
                        if row.get('date'):
                            rows[row['date']] = row
            except Exception:
                rows = {}
        rows[day] = flatten(data)
        with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            for k in sorted(rows):
                w.writerow(rows[k])

        body = json.dumps({'ok': True, 'file': 'records/%s.json' % day}, ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8765'))
    os.makedirs(REC_DIR, exist_ok=True)
    srv = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    print('word-review server: http://127.0.0.1:%d/' % port)
    print('records -> %s' % REC_DIR)
    srv.serve_forever()
