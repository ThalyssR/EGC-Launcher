import argparse
import base64
import functools
import hmac
import json
import mimetypes
import os
import re
import secrets
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs,urlsplit
from urllib.request import Request,urlopen

import game
import memory
import updates
import uuid
import lifecycle
import multi
from contextlib import nullcontext
from http.cookies import SimpleCookie
import voicebridge
from common import DATA,ROOT,VERSION,address,https,pack,read,save
from hub import Hub,JsonHandler

BASE=Path(os.getenv("EGC_BASE",ROOT))
PORT=37641
ORIGIN=f"http://127.0.0.1:{PORT}"
REDIRECT=ORIGIN+"/oauth/callback"

def startup(enabled):
    if sys.platform!="win32": return
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\CurrentVersion\Run") as key:
        if enabled:
            args=[sys.executable,str(BASE/"launcher.pyw"),"--startup"]
            winreg.SetValueEx(key,"EGC Launcher",0,winreg.REG_SZ,subprocess.list2cmdline(args))
        else:
            try: winreg.DeleteValue(key,"EGC Launcher")
            except FileNotFoundError: pass

def protect(value,decode=False):
    method="Unprotect" if decode else "Protect"
    script=f"Add-Type -AssemblyName System.Security; $v=[Convert]::FromBase64String([Console]::In.ReadToEnd()); [Console]::Write([Convert]::ToBase64String([Security.Cryptography.ProtectedData]::{method}($v,$null,[Security.Cryptography.DataProtectionScope]::CurrentUser)))"
    result=subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",script],input=base64.b64encode(value),capture_output=True,check=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    return base64.b64decode(result.stdout)

class Desktop:
    def __init__(self, sessions=None):
        self.sessions=sessions
        self.slot=sessions.slot if sessions else 1
        DATA.mkdir(parents=True,exist_ok=True)
        self.cfg=read(BASE/"community.json",{})
        self.settings={"profile":None,"startup":False,"notifications":True,"ram":{},"follow":True,"overlay":True,"telemetry":False,"onboarded":False,"profiles":[],"audio":{},**read(DATA/"settings.json",{})}
        if self.settings['profile'] and not self.settings['profiles']:
            self.settings['profiles']=[self.settings['profile']]
        legacy=DATA/'account.bin'
        active=self.settings.get('profile')
        if legacy.exists() and active and active['mode']=='microsoft':
            target=self.account_file(active); target.parent.mkdir(parents=True,exist_ok=True)
            if not target.exists(): legacy.replace(target)
        if sessions:
            if self.slot==2 or (active and sessions.busy(self.profile_id(active))): self.settings['profile']=None
            if self.slot==2: self.settings['audio']=read(DATA/'audio-2.json',{})
            if not read(DATA/'settings.json',{}).get('profiles') and self.settings['profiles']: self.persist(('profiles',))
            p=self.settings['profile']; sessions.claim(self.profile_id(p) if p else '',p['name'] if p else 'Sem conta')
        self.lock=threading.RLock()
        self.exiting=False
        self.game_job=None
        self.remote=self.cfg.get("hub","").rstrip("/")
        if self.remote and not self.remote.startswith("http://127.0.0.1:"): https(self.remote)
        self.hub=None if self.remote else Hub(DATA/"local-hub")
        self.auth={}
        self.secrets=read(DATA/"community-profiles.json",{})
        self.job={"phase":"idle","text":"","percent":0}
        self.process=None
        self.overlay=None
        self.overlay_value=None
        self.update=None
        self.touched=time.time()
        self.pending=None
        self.oauth_revision=0
        self.restarting=False
    def talk(self,action,data,token=""):
        if self.hub: return self.hub.dispatch(action,data,token)
        req=Request(self.remote+"/api/"+action,json.dumps(data).encode(),{"Content-Type":"application/json","Authorization":"Bearer "+token})
        try:
            with urlopen(req,timeout=12) as response: return json.load(response)
        except HTTPError as e:
            try: msg=json.load(e)["error"]
            except Exception: msg="Falha na comunidade."
            raise ValueError(msg) from None
    def profile_id(self,p):
        return p['mode']+':'+(p.get('uuid') or p['name'].lower())
    def account_file(self,p):
        from common import digest
        return DATA/'accounts'/(digest(self.profile_id(p))+'.bin')
    def transaction(self): return self.sessions.transaction() if self.sessions else nullcontext()
    def refresh_profiles(self):
        if self.sessions:
            disk=read(DATA/'settings.json',{})
            self.settings['profiles']=disk.get('profiles',self.settings['profiles'])
    def persist(self,keys=()):
        if not self.sessions: save(DATA/'settings.json',self.settings); return
        with self.transaction():
            path=DATA/'settings.json'; disk=read(path,{})
            for k in keys:
                if k=='profile' and self.slot==2: continue
                if k=='audio' and self.slot==2: save(DATA/'audio-2.json',self.settings[k]); continue
                disk[k]=self.settings[k]
            save(path,disk)
    def remember(self,p):
        self.refresh_profiles()
        self.settings['profiles']=[x for x in self.settings['profiles'] if self.profile_id(x)!=self.profile_id(p)]+[p]
        self.settings['profile']=p
        self.persist(('profiles','profile'))
    def switch(self,p):
        with self.transaction():
            if self.job['phase'] in ('install','playing','updating'): raise ValueError('Encerre o jogo antes de trocar de conta.')
            if p and self.sessions and self.sessions.busy(self.profile_id(p)): raise ValueError('Esta conta já está em uso em outro EGC Launcher.')
            if self.settings['profile'] and (not p or self.profile_id(p)!=self.profile_id(self.settings['profile'])):
                try: self.talk('leave',{},self.identity())
                except Exception: pass
            self.pending=None
            self.settings['profile']=p
            if self.sessions: self.sessions.claim(self.profile_id(p) if p else '',p['name'] if p else 'Sem conta')
            self.persist(('profile',))
    def exit(self):
        with self.lock:
            if self.exiting: return
            self.exiting=True
            if self.process and self.process.poll() is None: self.process.terminate()
        try: self.talk('leave',{},self.identity())
        except Exception: pass
    def identity(self):
        raise PermissionError("Recursos sociais aguardam autorização Xbox.")
    def report(self,label,progress):
        self.job={**self.job,"text":label,"percent":progress}
    def start(self,id,world=None,party_launch=False):
        with self.lock:
            if self.job["phase"] in ("install","playing","updating"): raise ValueError("Já existe uma sessão em andamento.")
            item=next((pack(p) for p in self.talk("catalog",{}) if p["id"]==id),None)
            if not item or item["maintenance"]: raise ValueError("Esta instância está indisponível.")
            if world: raise PermissionError("Convites integrados aguardam validação Xbox.")
            profile=self.settings.get("profile")
            if not profile or profile["mode"]!="microsoft": raise ValueError("Conecte uma conta Microsoft com Minecraft Java para jogar. O visitante pode consultar o catálogo.")
            ram=memory.effective(self.settings["ram"].get(id,item["ram"]))
            self.job={"phase":"install","text":"Verificando instância","percent":None,"pack":id,"download":False}
        def worker():
            try:
                try: game.engine()
                except ValueError:
                    self.report("Preparando os componentes do Minecraft",None)
                    game.prepare_engine(self.report)
                token=""
                if profile["mode"]=="microsoft":
                    ms=game.engine().microsoft_account
                    account_path=self.account_file(profile)
                    if not account_path.exists() and (DATA/'account.bin').exists():
                        account_path.parent.mkdir(parents=True,exist_ok=True)
                        (DATA/'account.bin').replace(account_path)
                    sealed=account_path.read_bytes()
                    account=ms.complete_refresh(self.cfg["microsoftClientId"],None,REDIRECT,protect(sealed,True).decode())
                    if account.get("id")!=profile.get("uuid"): raise ValueError("A conta Microsoft retornada não corresponde ao perfil salvo.")
                    account_path.write_bytes(protect(account["refresh_token"].encode()))
                    token=account["access_token"]
                    game.verify_entitlement(token,profile["uuid"])
                install_lock=multi.FileLock(DATA/'sessions'/'install.lock')
                install_lock.acquire(True)
                try:
                    if self.exiting: return
                    folder,version,changed=game.install(item,self.report,slot=self.slot)
                finally: install_lock.close()
                if changed and self.settings["telemetry"]:
                    try: self.talk("downloaded",{"id":id},self.identity())
                    except Exception: pass
                self.job={**self.job,"download":changed}
                with self.lock:
                    if self.exiting: return
                    voicebridge.apply_devices(folder,self.settings.get('audio',{}))
                    self.process=game.launch(item,folder,version,profile,token,ram,slot=self.slot)
                    try: self.game_job=lifecycle.bind_game(self.process)
                    except OSError:
                        self.process.terminate()
                        raise ValueError('Não foi possível vincular o processo do Minecraft ao launcher.')
                self.job={**self.job,"phase":"playing","text":"Minecraft em execução","percent":100}
                if party_launch:
                    try: self.talk("play",{"id":id},self.identity())
                    except (ValueError,OSError,PermissionError): pass
                code=self.process.wait()
                self.job={"phase":"idle" if code==0 else "error","text":"Jogo encerrado" if code==0 else f"Minecraft fechou com código {code}. Consulte {folder/'logs'/'egc-launch.log'}.","percent":0}
            except Exception as e: self.job={"phase":"error","text":str(e),"percent":0}
            finally:
                self.process=None
                lifecycle.close_job(self.game_job); self.game_job=None
                self.set_overlay([])
        threading.Thread(target=worker,daemon=True).start()
        return self.job
    def set_overlay(self,members):
        with self.lock:
            if not self.settings["overlay"] or self.job["phase"]!="playing": members=[]
            if members==self.overlay_value and (not members or self.overlay and self.overlay.poll() is None): return
            if members and (not self.overlay or self.overlay.poll() is not None):
                self.overlay=subprocess.Popen([sys.executable,str(ROOT/"overlay.py")],stdin=subprocess.PIPE,text=True,encoding="utf-8",creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),env={**os.environ,"PYTHONIOENCODING":"utf-8"})
            if self.overlay and self.overlay.poll() is None:
                try:
                    self.overlay.stdin.write(json.dumps(members)+"\n")
                    self.overlay.stdin.flush()
                except OSError: pass
            self.overlay_value=members
    def api(self,action,d):
        if self.exiting: raise ValueError('O launcher está encerrando.')
        if action in ('accounts','account/select','account/delete','guest','logout','settings','audio','update','play'):
            with self.transaction():
                self.refresh_profiles()
                return self._api(action,d)
        return self._api(action,d)
    def _api(self,action,d):
        self.touched=time.time()
        if action=="memory": return memory.info()
        if action=="state": return {"memory":memory.info(),"settings":self.settings,"version":VERSION,"job":self.job,"update":self.update and self.update["version"],"discord":self.cfg.get("discord",""),"ice":self.cfg.get("iceServers",[]),"local":not self.remote,"startup":"--startup" in sys.argv,"oauthRevision":self.oauth_revision,"slot":self.slot}
        if action=='exit':
            self.exit()
            return {}
        if action=='audio':
            audio={k:str(d.get(k,''))[:250] for k in ('inputDevice','outputDevice','inputLabel','outputLabel')}
            self.settings['audio']=audio; self.persist(('audio',)); return audio
        if action=='accounts':
            return [{'id':self.profile_id(p),'name':p['name'],'mode':p['mode'],'busy':bool(self.sessions and self.sessions.busy(self.profile_id(p)))} for p in self.settings['profiles']]
        if action in ('account/select','account/delete'):
            p=next((p for p in self.settings['profiles'] if self.profile_id(p)==d.get('id')),None)
            if not p: raise ValueError('Conta não encontrada.')
            if self.sessions and self.sessions.busy(self.profile_id(p)): raise ValueError('Esta conta já está em uso em outro EGC Launcher.')
            if action=='account/select': self.switch(p)
            else:
                if self.job['phase'] in ('install','playing','updating'): raise ValueError('Encerre o jogo antes de remover uma conta.')
                if self.settings['profile'] and self.profile_id(self.settings['profile'])==self.profile_id(p): self.switch(None)
                self.settings['profiles'].remove(p)
                self.account_file(p).unlink(missing_ok=True)
                if self.sessions: self.secrets=read(DATA/'community-profiles.json',{})
                key='|'.join([self.remote,p['mode'],p.get('uuid') or p['name'].lower()]); self.secrets.pop(key,None)
                save(DATA/'community-profiles.json',self.secrets)
                self.persist(('profiles','profile'))
            return self.settings
        if action=="catalog": return self.talk("catalog",{})
        if action=="status": return game.ping(next(p["server"] for p in self.talk("catalog",{}) if p["id"]==d["id"]))
        if action=="play": return self.start(d["id"],d.get("world"),bool(d.get("partyLaunch")))
        if action=="overlay":
            return {}
            self.set_overlay([{"name":str(m.get("name",""))[:16],"talk":bool(m.get("talk"))} for m in d.get("members",[])[:8]])
            return {}
        if action=="settings":
            with self.lock:
                if self.sessions:
                    disk=read(DATA/"settings.json",{})
                    for k in ("startup","notifications","overlay","follow","telemetry","onboarded","ram"):
                        if k in disk: self.settings[k]=disk[k]
                if "startup" in d and bool(d["startup"])!=self.settings["startup"]: startup(bool(d["startup"]))
                for k in ("startup","notifications","overlay","follow","telemetry","onboarded"):
                    if k in d: self.settings[k]=bool(d[k])
                if "ram" in d:
                    from common import slug
                    id=slug(d["id"]); ram=memory.validate(d["ram"])
                    if ram: self.settings["ram"][id]=ram
                    else: self.settings["ram"].pop(id,None)
                self.persist(tuple(k for k in ('startup','notifications','overlay','follow','telemetry','onboarded','ram') if k in d))
            return self.settings
        if action=="guest":
            if not re.fullmatch(r"[a-zA-Z0-9_]{3,16}",d.get("name","")): raise ValueError("Use um nick com 3 a 16 letras, números ou _.")
            p={"mode":"guest","name":d["name"]}; self.switch(p); self.remember(p)
            return self.settings
        if action=="logout":
            self.switch(None)
            return {}
        if action=="microsoft":
            if self.job["phase"] in ("install","playing","updating"): raise ValueError("Encerre o jogo antes de trocar de conta.")
            cid=self.cfg.get("microsoftClientId")
            if not cid: raise ValueError("O administrador precisa configurar microsoftClientId em community.json para liberar o login Microsoft.")
            try: mc=game.engine()
            except ValueError: mc=game.prepare_engine(lambda *args:None)
            url,state,verifier=mc.microsoft_account.get_secure_login_data(cid,REDIRECT)
            self.pending=(state,verifier,time.time()+600)
            webbrowser.open(url)
            return {}
        if action.startswith("hub/"):
            raise PermissionError("Recursos sociais aguardam autorização e validação Xbox.")
        if action=="check-update":
            self.update=updates.latest(self.cfg.get("releaseRepository",""))
            return {"version":self.update and self.update["version"]}
        if action=="update":
            if self.sessions and len(self.sessions.active())>1: raise ValueError("Feche o outro EGC Launcher antes de atualizar.")
            with self.lock:
                if not self.update or self.job["phase"] in ("playing","install","updating"): raise ValueError("Atualização indisponível durante uma sessão.")
                self.job={"phase":"updating","text":"Atualizando EGC Launcher","percent":0}
            if self.sessions: self.sessions.update(updating=True)
            def work():
                try:
                    updates.apply(self.update,self.report)
                    self.job={"phase":"restart","text":"Reiniciando…","percent":100}
                except Exception as e:
                    self.job={"phase":"error","text":str(e),"percent":0}
                    if self.sessions: self.sessions.update(updating=False)
            threading.Thread(target=work,daemon=True).start()
            return {}
        raise ValueError("Operação desconhecida.")
    def oauth(self,url):
        pending=self.pending
        if not pending or pending[2]<time.time(): raise ValueError("Login expirado.")
        ms=game.engine().microsoft_account
        code=ms.parse_auth_code_url(url,pending[0])
        self.pending=None
        account=ms.complete_login(self.cfg["microsoftClientId"],None,REDIRECT,code,pending[1])
        game.verify_entitlement(account["access_token"],account["id"])
        skins=account.get("skins",[])
        skin=next((s["url"] for s in skins if s.get("state")=="ACTIVE"),"").replace("http://","https://")
        p={"mode":"microsoft","name":account["name"],"uuid":account["id"],"skin":skin}
        with self.transaction():
            if self.sessions and self.sessions.busy(self.profile_id(p)): raise ValueError('Esta conta já está em uso em outro EGC Launcher.')
            if self.job['phase'] in ('install','playing','updating'): raise ValueError('Encerre o jogo antes de trocar de conta.')
            target=self.account_file(p); target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(protect(account['refresh_token'].encode()))
            self.switch(p); self.remember(p); self.oauth_revision+=1

class LocalServer(ThreadingHTTPServer):
    allow_reuse_address=os.name!="nt"
    def server_bind(self):
        if os.name=="nt": self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()

def confirm_second():
    if '--startup' in sys.argv: return False
    if sys.platform=='win32':
        import ctypes
        return ctypes.windll.user32.MessageBoxW(0,'Você tem certeza que deseja abrir outro launcher?','EGC Launcher',0x24|0x100)==6
    return '--second' in sys.argv

def main():
    global PORT,ORIGIN,REDIRECT
    sessions=multi.Sessions(DATA)
    if not sessions.acquire(confirm_second): return
    try:
        PORT=37641 if sessions.slot==1 else 37643
        ORIGIN=f'http://127.0.0.1:{PORT}'; REDIRECT=ORIGIN+'/oauth/callback'
        with sessions.transaction(): app=Desktop(sessions)
        run_session(app,sessions)
    finally: sessions.close()
    if app.restarting: subprocess.Popen([sys.executable,str(BASE/'launcher.pyw')])

def start_shared_tray(sessions, executable):
    # Start the tray before the native shell so it wins the shell's named mutex.
    # Each session may request it; the mutex ensures only one visible icon.
    ready=sessions.root/f'tray-ready-{os.getpid()}-{secrets.token_hex(6)}.txt'
    powershell=Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32'/'WindowsPowerShell'/'v1.0'/'powershell.exe'
    log=DATA/'tray.log'
    try:
        with log.open('ab') as out:
            proc=subprocess.Popen([str(powershell),'-NoLogo','-NoProfile','-NonInteractive','-STA',
                '-ExecutionPolicy','RemoteSigned','-File',str(ROOT/'tray.ps1'),
                str(sessions.root),str(executable),str(ready)],
                stdout=out,stderr=out,creationflags=subprocess.CREATE_NO_WINDOW)
        until=time.monotonic()+15
        while time.monotonic()<until:
            if ready.exists(): return True
            if proc.poll() is not None: return ready.exists()
            time.sleep(.05)
        return ready.exists()
    except OSError as exc:
        with log.open('a',encoding='utf-8') as out: out.write(f'\nBandeja compartilhada: {exc}\n')
        return False
    finally:
        ready.unlink(missing_ok=True)

def run_session(app,sessions):
    cookie_name=f'egcSession{sessions.slot}'
    title=f'EGC Launcher · ElGatoCarioca [{sessions.slot}-{os.getpid()}]'
    cookie=secrets.token_urlsafe(32)
    entry=secrets.token_urlsafe(32)
    class Handler(JsonHandler):
        def authorized(self):
            cookies=SimpleCookie()
            try: cookies.load(self.headers.get('Cookie',''))
            except Exception: return False
            return self.headers.get('Host')==f'127.0.0.1:{PORT}' and cookie_name in cookies and hmac.compare_digest(cookies[cookie_name].value,cookie)
        def do_GET(self):
            loc=urlsplit(self.path)
            if self.headers.get("Host")!=f"127.0.0.1:{PORT}": return self.send({},403)
            if loc.path=="/open" and parse_qs(loc.query).get("k")==[entry]:
                self.send_response(303)
                self.send_header("Set-Cookie",f"{cookie_name}={cookie}; HttpOnly; SameSite=Strict; Path=/")
                self.send_header("Location","/"); self.end_headers(); return
            if loc.path=="/oauth/callback":
                try: app.oauth(ORIGIN+self.path); msg="Conta conectada. Volte para o EGC Launcher."
                except ValueError as e: msg=str(e)
                except Exception: msg="Falha ao conectar a conta. Verifique a permissão do aplicativo e tente novamente."
                return self.send(msg.encode(),kind="text/plain; charset=utf-8")
            if not self.authorized(): return self.send({"error":"Abra Iniciar.cmd."},403)
            root=(ROOT/"web").resolve()
            path=(root/(loc.path.lstrip("/") or "index.html")).resolve()
            if not path.is_relative_to(root) or not path.is_file(): return self.send({},404)
            kind={".js":"text/javascript; charset=utf-8",".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",".svg":"image/svg+xml"}.get(path.suffix)
            content=path.read_bytes()
            if path.name=="index.html": content=content.replace("EGC Launcher · ElGatoCarioca</title>".encode(),(title+"</title>").encode())
            return self.send(content,kind=kind or mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        def do_POST(self):
            if not self.authorized() or self.headers.get("Origin")!=ORIGIN or self.headers.get("Content-Type","").split(";")[0]!="application/json": return self.send({},403)
            try: self.send(app.api(self.path.removeprefix("/api/"),self.payload()))
            except PermissionError as e: self.send({"error":str(e)},403)
            except Exception as e: self.send({"error":str(e) or "Falha na operação."},400)
    server=LocalServer(('127.0.0.1',PORT),Handler)
    url=ORIGIN+'/open?k='+entry
    sessions.update(url=url,title=title)
    def watch():
        while True:
            time.sleep(.5)
            if app.exiting or app.job['phase']=='restart':
                app.restarting=app.job['phase']=='restart'
                if not app.restarting: app.exit()
                server.shutdown(); return
            if shell is not None and shell.poll() is not None:
                app.exit()
                continue
            command=sessions.root/f'{sessions.slot}.quit.json'
            if command.exists():
                try:
                    d=read(command,{}); command.unlink(missing_ok=True)
                    if d.get('action')=='quit' and d.get('pid')==os.getpid(): app.exit()
                except OSError: pass
            if sys.platform!='win32' and '--headless' not in sys.argv and time.time()-app.touched>100: app.exit()
    shell=None
    try:
        if '--headless' in sys.argv:
            print(url,flush=True)
        elif sys.platform=='win32':
            hidden='--startup' in sys.argv and app.settings['onboarded']
            executable=ROOT/'native'/'EGC Launcher.exe'
            start_shared_tray(sessions, executable)
            shell=subprocess.Popen([str(executable),str(sessions.root),str(sessions.slot),str(os.getpid()),'hidden' if hidden else 'show'])
            sessions.update(shellPid=shell.pid)
        else:
            webbrowser.open(url)
        threading.Thread(target=watch,daemon=True).start()
        server.serve_forever()
    finally:
        if shell is not None and shell.poll() is None:
            save(sessions.command(sessions.slot),{'action':'shutdown','pid':os.getpid()})
            try: shell.wait(timeout=5)
            except subprocess.TimeoutExpired: shell.terminate()
        if app.process and app.process.poll() is None: app.process.terminate()
        lifecycle.close_job(app.game_job)
        server.server_close()
        if app.overlay and app.overlay.stdin: app.overlay.stdin.close()
if __name__=='__main__': main()
