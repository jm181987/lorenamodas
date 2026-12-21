from branding import assets, metadata
import base64, html, json, os, re, secrets, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import threading

password = os.getenv('ADMIN_PASSWORD','').encode()
url = os.getenv('DATABASE_URL','').strip()
port = int(os.getenv('PORT') or 3000)
seed = Path('seed.json').read_text()
snapshot = (0, json.loads(seed))
lock = threading.Lock()
ready = threading.Event()

def connect():
    if url == 'sqlite:test.db':
        import sqlite3
        return sqlite3.connect('test.db')
    import psycopg
    return psycopg.connect(url, connect_timeout=5, options='-c statement_timeout=10000')

def query(sql, *args):
    db = connect()
    try:
        cur = db.execute(sql if url == 'sqlite:test.db' else sql.replace('?', '%s'), args)
        row = cur.fetchone() if cur.description else None
        db.commit()
        return row
    finally:
        db.close()

def remember(rev, doc):
    global snapshot
    with lock:
        if rev > snapshot[0]:
            snapshot = (rev, doc)

def refresh():
    if not ready.is_set():
        if url == 'sqlite:test.db' or not query("SELECT to_regclass('lorena_site')")[0]:
            query('CREATE TABLE IF NOT EXISTS lorena_site (id integer PRIMARY KEY, rev integer NOT NULL, doc text NOT NULL, previous text)')
        if not query('SELECT 1 FROM lorena_site WHERE id=1'):
            query('INSERT INTO lorena_site(id,rev,doc) VALUES(1,1,?) ON CONFLICT(id) DO NOTHING', seed)
    row = query('SELECT rev, CASE WHEN rev > ? THEN doc END FROM lorena_site WHERE id=1', snapshot[0])
    if row is None:
        raise RuntimeError('Store row missing')
    if row[1] is not None:
        doc = json.loads(row[1])
        render(doc)
        remember(row[0], doc)
    if not ready.is_set():
        print('Database connected', flush=True)
    ready.set()

def synchronize():
    while True:
        try:
            refresh()
        except Exception as exc:
            ready.clear()
            print('Database sync failed:',type(exc).__name__,getattr(exc,'sqlstate',None),
                  'retrying in 15s',flush=True)
        time.sleep(15)

def render(d):
    values = {k:html.escape(v) for k,v in d.items() if isinstance(v,str) and k!='modelo'}
    values.update({k:html.escape(v[2]) for k,v in d['campos'].items()})
    for key in ['PRODUTOS','GALERIA','TAMANHOS','CATEGORIAS','faixa1','faixa2','WhatsApp']:
        values['WA_JSON' if key=='WhatsApp' else key] = json.dumps(d[key],allow_nan=False).replace('<',r'\u003c')
    return re.sub(r'\{\{([^{}]+)\}\}', lambda m:values[m[1]], d['modelo'])

def validate(d):
    if d.get('Imagem social','').strip() and not d['Imagem social'].strip().startswith('https://'):
        raise ValueError
    for k in ['WhatsApp','Instagram','Grupo VIP','Créditos']:
        if not d[k].startswith('https://'): raise ValueError
    if not d['TAMANHOS'] or any(not re.fullmatch(r'[\w /.-]{1,20}',t) for t in d['TAMANHOS']):
        raise ValueError
    if d['CATEGORIAS'][0]!='Tudo': raise ValueError
    ids=set()
    for p in d['PRODUTOS']:
        if not re.fullmatch('[a-z0-9-]+',p['id']) or p['id'] in ids or not p['nome'].strip() or p['precoRef']<0 or p['cat'] not in d['CATEGORIAS'][1:] or not p['foto']:
            raise ValueError
        ids.add(p['id'])
    for g in d['GALERIA']:
        if not g['url'].startswith('https://') or not g['foto']: raise ValueError
    render(d)

class Site(BaseHTTPRequestHandler):
    timeout=20
    def reply(self,body,status=200,mime='text/plain'):
        if isinstance(body,str):
            body=body.encode()
            mime+='; charset=utf-8'
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','public,max-age=31536000,immutable' if mime=='image/jpeg' and self.path.startswith('/media/') else 'no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        if self.command!='HEAD': self.wfile.write(body)

    def do_GET(self):
        path=self.path.split('?')[0]
        if path in assets:
            body,mime=assets[path]
            return self.reply(body,200,mime)
        if path in ('/admin','/admin/'):
            return self.reply(Path('admin.html').read_text(),200,'text/html')
        if re.fullmatch('/media/[0-9a-f]{16}',path) and Path(path[1:]).is_file():
            return self.reply(base64.b64decode(Path(path[1:]).read_bytes()),200,'image/jpeg')
        if path=='/admin/health':
            if len(password)<16 or not ready.is_set():
                return self.reply('unavailable',503)
            return self.reply('ok')
        if path in ('/health','/health/'):
            return self.reply('ok')
        if path=='/':
            doc=snapshot[1]
            try:
                page=metadata(render(doc),doc,self.headers.get('Host',''))
            except ValueError:
                return self.reply('Invalid request',400)
            return self.reply(page,200,'text/html')
        self.reply('404',404)
    do_HEAD=do_GET

    def do_POST(self):
        if self.path not in ('/load','/previous','/save','/preview'):
            return self.reply('404',404)
        if len(password)<16 or not ready.is_set():
            return self.reply('Administração indisponível. Verifique a configuração no Coolify.',503)
        if not secrets.compare_digest(self.headers.get('X-Admin','').encode(),base64.b64encode(password)):
            time.sleep(1)
            return self.reply('Senha incorreta',401)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=24000000: return self.reply('Limite de 24 MB',413)
            data=json.loads(self.rfile.read(size))
            if self.path in ('/load','/previous'):
                rev,doc,old=query('SELECT rev,doc,previous FROM lorena_site WHERE id=1')
                if self.path=='/previous' and not old: return self.reply('Sem versão anterior',404)
                return self.reply(json.dumps([rev,json.loads(old if self.path=='/previous' else doc)],ensure_ascii=False))
            rev,d=data
            validate(d)
            if self.path=='/preview': return self.reply(render(d))
            row=query('UPDATE lorena_site SET previous=doc,doc=?,rev=rev+1 WHERE id=1 AND rev=? RETURNING rev',json.dumps(d,ensure_ascii=False),rev)
            if not row: return self.reply('Outra edição foi publicada. Recarregue a página.',409)
            remember(row[0],d)
            self.reply(str(row[0]))
        except (ValueError,TypeError,KeyError,IndexError,AttributeError):
            self.reply('Confira categorias, tamanhos, fotos, nomes, preços, links HTTPS e modelo.',400)

        except Exception as exc:
            print('Admin request failed:',type(exc).__name__,flush=True)
            self.reply('Serviço indisponível. Tente novamente.',503)

if __name__=='__main__':
    server = ThreadingHTTPServer(('0.0.0.0',port),Site)
    print(f'Store listening on 0.0.0.0:{port}',flush=True)
    if len(password)<16:
        print('Admin disabled: ADMIN_PASSWORD requires 16 or more characters',flush=True)
    if url:
        threading.Thread(target=synchronize,daemon=True).start()
    else:
        print('DATABASE_URL missing: serving original storefront read-only',flush=True)
    server.serve_forever()
