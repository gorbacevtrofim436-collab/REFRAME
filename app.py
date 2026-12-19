from contextlib import closing
import os, json, sqlite3, uuid
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from engine import compose, genres, stories, angles, moods

ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('REFRAME_DB',ROOT/'data/history.sqlite3'))
def setup():
    DB.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, owner TEXT, saved TEXT DEFAULT CURRENT_TIMESTAMP, payload TEXT)')
class API(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT/'static'),**kwargs)
    def respond(self,obj,status=200):
        raw=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)
    def owner(self):
        return str(uuid.UUID(self.headers.get('X-Project-Key','')))
    def do_GET(self):
        if self.path.startswith('/reference/') and self.path[11:] in stories:
            raw=(ROOT/'references'/(self.path[11:]+'.png')).read_bytes()
            self.send_response(200)
            self.send_header('Content-Type','image/png')
            self.end_headers()
            return self.wfile.write(raw)
        if self.path=='/api/config':
            return self.respond(dict(frames=json.loads((ROOT/"prompts/frames.json").read_text()),genres=genres,stories=stories,angles=angles,moods=moods))
        if self.path in ['/health','/api/history']:
            try:
                with closing(sqlite3.connect(DB)) as db, db:
                    if self.path=='/health':
                        db.execute('select id from projects limit 1')
                        return self.respond({'ok':True})
                    rows=db.execute('SELECT id,saved,payload FROM projects WHERE owner=? ORDER BY id DESC LIMIT 50',(self.owner(),))
                    return self.respond([dict(id=i,date=d,**json.loads(p)) for i,d,p in rows])
            except ValueError: return self.respond({},400)
        return super().do_GET()
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=20000: raise ValueError
            data=json.loads(self.rfile.read(n))
            if self.path=='/api/delete':
                with closing(sqlite3.connect(DB)) as db, db:
                    db.execute('DELETE FROM projects WHERE owner=? AND id=?',(self.owner(),int(data['id'])))
                return self.respond({'ok':True})
            if self.path!='/api/generate': return self.respond({},404)
            prompts=compose(data)
            with closing(sqlite3.connect(DB)) as db, db:
                db.execute('INSERT INTO projects(owner,payload) VALUES (?,?)',(self.owner(),json.dumps(dict(data=data,prompts=prompts))))
            self.respond(prompts)
        except (ValueError,AttributeError,KeyError,TypeError,OverflowError):
            self.respond({'error':'Проверьте текст сцены и выбранные параметры.'},400)
if __name__=='__main__':
    setup()
    ThreadingHTTPServer((os.getenv('HOST','127.0.0.1'),int(os.getenv('PORT','8785'))),API).serve_forever()
