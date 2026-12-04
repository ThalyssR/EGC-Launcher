"""Serviço da comunidade. Usa apenas a biblioteca padrão do Python."""
import argparse
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import threading
import time
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import shutil
from pathlib import Path

from voicebridge import duplicate_pairs
from common import DATA, ROOT, address, digest, pack, read, slug, configured_secret


def turn_credentials(uid, now):
    """Coturn REST: segredo somente no host; credencial temporária por usuário."""
    secret=os.getenv("EGC_TURN_SECRET", "")
    urls=[u.strip() for u in os.getenv("EGC_TURN_URLS", "").split(",") if u.strip()]
    if not configured_secret(secret) or not urls or any(not u.startswith(("turn:", "turns:")) for u in urls): return []
    username=f"{int(now)+86400}:{uid}"
    credential=base64.b64encode(hmac.new(secret.encode(),username.encode(),hashlib.sha1).digest()).decode()
    return [{"urls":urls,"username":username,"credential":credential}]


class Hub:
    def __init__(self, folder):
        folder.mkdir(parents=True, exist_ok=True)
        self.db = folder / "community.sqlite"
        self.lock = threading.RLock()
        with closing(sqlite3.connect(self.db)) as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS packs(id TEXT PRIMARY KEY, doc TEXT);
            CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, token TEXT UNIQUE, name TEXT, seen REAL DEFAULT 0, party TEXT, launcher REAL DEFAULT 0, call REAL DEFAULT 0, game REAL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS friends(a TEXT, b TEXT, accepted INT DEFAULT 0, PRIMARY KEY(a,b));
            CREATE TABLE IF NOT EXISTS invites(target TEXT, leader TEXT, PRIMARY KEY(target,leader));
            CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT, target TEXT, sender TEXT, kind TEXT, doc TEXT, created REAL);
            CREATE TABLE IF NOT EXISTS downloads(pack TEXT PRIMARY KEY, total INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS codes(code TEXT PRIMARY KEY, uid TEXT, expires REAL);
            CREATE TABLE IF NOT EXISTS bindings(pack TEXT, player TEXT, uid TEXT, PRIMARY KEY(pack,player), UNIQUE(pack,uid));
            """)
            if "voice" not in {row[1] for row in db.execute("PRAGMA table_info(users)")}:
                db.execute("ALTER TABLE users ADD COLUMN voice TEXT DEFAULT '{}'")
            if "session" not in {row[1] for row in db.execute("PRAGMA table_info(users)")}:
                db.execute("ALTER TABLE users ADD COLUMN session TEXT DEFAULT ''")
            if not db.execute("SELECT 1 FROM meta WHERE key='seeded'").fetchone():
                db.executemany("INSERT INTO packs VALUES(?,?)", [(i["id"], json.dumps(pack(i))) for i in read(ROOT/"catalog.json",[])])
                db.execute("INSERT INTO meta VALUES('seeded')")
            db.commit()

    def dispatch(self, action, d, token=""):
        with self.lock, closing(sqlite3.connect(self.db)) as db, db:
            db.row_factory = sqlite3.Row
            run = db.execute
            now = time.time()
            def catalog():
                return sorted((json.loads(r[0]) for r in run("SELECT doc FROM packs")), key=lambda x:(x["order"],x["name"]))
            if action == "catalog": return catalog()
            if action == "editorial":
                from editorial import feed
                return feed(db)
            raise PermissionError("Recursos sociais aguardam autorização Xbox.")


class JsonHandler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,value,status=200,kind="application/json; charset=utf-8"):
        body=value if isinstance(value,bytes) else json.dumps(value,ensure_ascii=False).encode()
        self.send_response(status)
        for key,val in {"Content-Type":kind,"Content-Length":str(len(body)),"Cache-Control":"no-store","X-Content-Type-Options":"nosniff","X-Frame-Options":"DENY","Referrer-Policy":"no-referrer"}.items(): self.send_header(key,val)
        self.end_headers()
        self.wfile.write(body)
    def payload(self):
        size=int(self.headers.get("Content-Length",0))
        if size>160000 or size<0: raise ValueError("Mensagem muito grande.")
        data=json.loads(self.rfile.read(size) or b"{}")
        if not isinstance(data,dict): raise ValueError("Formato inválido.")
        return data

def serve():
    parser=argparse.ArgumentParser()
    parser.add_argument("--bind",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=37642)
    args=parser.parse_args()
    hub=Hub(DATA/"hub")
    admin_key=os.getenv("EGC_ADMIN_KEY", "")
    turn_key=os.getenv("EGC_TURN_SECRET", "")
    if admin_key and not configured_secret(admin_key):
        raise ValueError("EGC_ADMIN_KEY deve ser gerada com openssl rand -hex 32.")
    if turn_key and (not configured_secret(turn_key) or turn_key==admin_key):
        raise ValueError("EGC_TURN_SECRET deve ser uma chave aleatória independente.")
    if admin_key:
        from admin_site import start_admin
        start_admin(hub)
    class Handler(JsonHandler):
        def do_GET(self):
            match=re.fullmatch(r"/packs/([a-f0-9]{64})\.mrpack",self.path)
            if not match: return self.send({},404)
            path=DATA/'hub'/'uploads'/(match[1]+'.mrpack')
            if not path.is_file(): return self.send({},404)
            with path.open('rb') as src:
                self.send_response(200)
                self.send_header('Content-Type','application/octet-stream')
                self.send_header('Content-Disposition','attachment; filename="modpack.mrpack"')
                self.send_header('Content-Length',str(path.stat().st_size))
                self.send_header('X-Content-Type-Options','nosniff')
                self.end_headers()
                try: shutil.copyfileobj(src,self.wfile,1024*1024)
                except (BrokenPipeError,ConnectionResetError): pass
        def do_POST(self):
            try:
                if self.path.startswith("/api/admin/"): raise PermissionError("Rota privada.")
                if not self.path.startswith("/api/"): raise ValueError("Rota inválida.")
                self.send(hub.dispatch(self.path[5:],self.payload(),self.headers.get("Authorization","").removeprefix("Bearer ")))
            except PermissionError as e: self.send({"error":str(e)},403)
            except Exception as e: self.send({"error":str(e)},400)
    print(f"Hub em {args.bind}:{args.port}.",flush=True)
    ThreadingHTTPServer((args.bind,args.port),Handler).serve_forever()

if __name__=="__main__": serve()

