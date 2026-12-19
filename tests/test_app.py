import json, tempfile, threading, unittest, urllib.request, uuid
from pathlib import Path
import app
from engine import *

class Test(unittest.TestCase):
    def test_gallery(self):
        frames=json.loads(Path('prompts/frames.json').read_text())
        self.assertEqual(len(set(j[0] for j in frames[:18])),18)
        for k,(_,scene,fixed) in stories.items():
            result=compose(dict(scene=scene,fixed=fixed,genres=list(genres),angle=angles[0],mood=moods[0]))
            for g,p in result.items():
                path='static/frames/'+k+'-'+g
                self.assertIn([path,p,'references/'+k+'.png'],frames)
                self.assertTrue(Path(path+'.png').stat().st_size>10000)
    def test_invalid(self):
        for gs in [[],['unknown']]:
            with self.assertRaises(ValueError):
                compose(dict(scene='Дождь',angle=angles[0],mood=moods[0],genres=gs))
    def test_history(self):
        with tempfile.TemporaryDirectory() as temp:
            app.DB=Path(temp)/'tmp.db'
            app.setup()
            server=app.ThreadingHTTPServer(('127.0.0.1',0),app.API)
            threading.Thread(target=server.serve_forever,daemon=True).start()
            a,b=str(uuid.uuid4()),str(uuid.uuid4())
            def req(key,path,data=None):
                url=f'http://127.0.0.1:{server.server_port}/api/'+path
                with urllib.request.urlopen(urllib.request.Request(url,json.dumps(data).encode() if data else None,{'X-Project-Key':key})) as r:
                    return json.load(r)
            try:
                res=req(a,'generate',dict(scene='Летит самолёт',fixed='Синий хвост',genres=['sci'],angle=angles[2],mood=moods[1]))
                self.assertIn('Синий хвост',res['sci'])
                self.assertEqual(req(b,'history'),[])
                req(b,'delete',{'id':1})
                self.assertEqual(req(a,'history')[0]['prompts'],res)
                req(a,'delete',{'id':1})
                self.assertEqual(req(a,'history'),[])
            finally:
                server.shutdown()
                server.server_close()
