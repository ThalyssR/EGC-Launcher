import hashlib
import io
import json
import os
import re
import shutil
import socket
import site
import sys
import struct
import subprocess
import uuid
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen
from common import DATA, VERSION, address, https, read, save, slug

def engine():
    private=DATA/"components"/f"py{sys.version_info.major}{sys.version_info.minor}-mc8"
    if private.is_dir() and str(private) not in sys.path: site.addsitedir(str(private))
    try:
        import minecraft_launcher_lib as mc
        return mc
    except ImportError:
        raise ValueError("Prepare o motor do Minecraft pelo botão Jogar agora.")

def prepare_engine(report):
    from multi import FileLock
    lock=FileLock(DATA/'sessions'/'engine.lock'); lock.acquire(True)
    try:
        try: return engine()
        except ValueError: return _prepare_engine(report)
    finally: lock.close()

def _prepare_engine(report):
    import ensurepip
    target=DATA/"components"/f"py{sys.version_info.major}{sys.version_info.minor}-mc8"
    target.parent.mkdir(parents=True,exist_ok=True)
    stage=target.with_suffix(".partial")
    if stage.exists(): shutil.rmtree(stage)
    env={**os.environ,"PYTHONIOENCODING":"utf-8"}
    wheel=next((Path(ensurepip.__file__).parent/"_bundled").glob("pip-*.whl"),None)
    if wheel: env["PYTHONPATH"]=str(wheel)
    cmd=[sys.executable,"-m","pip","--disable-pip-version-check","install","--no-input","--retries","1","--timeout","20","--target",str(stage),"minecraft-launcher-lib==8.0"]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",env=env,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0)) as proc:
        for line in proc.stdout:
            if line.startswith(("Collecting","Installing","Downloading")): report(line.strip()[:110],None)
        if proc.wait(): raise ValueError("O motor de jogo precisa de acesso ao PyPI. Confira a conexão e tente novamente.")
    if target.exists(): shutil.rmtree(target)
    stage.rename(target)
    return engine()

def download(url, dest, expected, algorithm, progress, limit=2*1024**3):
    hasher=hashlib.new(algorithm)
    with urlopen(Request(https(url), headers={"User-Agent":"EGC-Launcher/0.1"}),timeout=45) as response, dest.open("wb") as out:
        https(response.geturl())
        size=int(response.headers.get("Content-Length") or 0)
        received=0
        while block:=response.read(256*1024):
            received+=len(block)
            if received>limit: raise ValueError("O arquivo excedeu o limite de tamanho.")
            out.write(block)
            hasher.update(block)
            progress(received,size)
    if hasher.hexdigest().lower()!=expected.lower(): raise ValueError("A integridade do download não confere. Publique o hash correto.")

def safe_path(rel):
    if not isinstance(rel,str) or not rel or len(rel)>240: raise ValueError("Caminho de pacote inválido.")
    parts=rel.split("/")
    if any(not p or p in (".","..") or re.search(r'[\\:<>"|?*\x00-\x1f]',p) or p.endswith((" ",".")) or p.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(10)),*(f"LPT{i}" for i in range(10))} for p in parts):
        raise ValueError("O pacote contém um caminho inválido.")
    return Path(*parts)

def managed(rel):
    p=safe_path(rel)
    if p.parts[0].lower() in {"saves","screenshots","logs","backups","egc-instance.json","servers.dat","options.txt"}:
        raise ValueError(f"O modpack tenta substituir dados pessoais: {rel}")
    return p

def prepare_pack(archive,stage,mc_version,report):
    paths=set()
    with zipfile.ZipFile(archive) as z:
        if len(z.infolist())>30000 or sum(i.file_size for i in z.infolist())>4*1024**3: raise ValueError("Pacote grande demais.")
        if z.getinfo("modrinth.index.json").file_size>8*1024**2: raise ValueError("Índice do pacote grande demais.")
        index=json.loads(z.read("modrinth.index.json"))
        deps=index["dependencies"]
        if index.get("game")!="minecraft" or index.get("formatVersion")!=1 or deps["minecraft"]!=mc_version: raise ValueError("A versão do painel precisa ser igual à do .mrpack.")
        loaders={"fabric-loader":"fabric","quilt-loader":"quilt","forge":"forge","neoforge":"neoforge"}
        extras=set(deps)-{"minecraft"}
        if len(extras)>1 or extras-set(loaders): raise ValueError("Carregador do modpack incompatível.")
        if any(not isinstance(v,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,100}",v) for v in deps.values()):
            raise ValueError("Versão de dependência inválida.")
        files=[f for f in index["files"] if f.get("env",{}).get("client","required")=="required"]
        if len(files)>15000: raise ValueError("O pacote contém arquivos demais.")
        for n,file in enumerate(files):
            rel=file["path"]
            dest=stage/managed(rel)
            dest.parent.mkdir(parents=True,exist_ok=True)
            algo="sha512" if "sha512" in file["hashes"] else "sha1"
            for url in file["downloads"]:
                try:
                    download(url,dest,file["hashes"][algo],algo,lambda a,b:report(f"Instalando {dest.name}",10+55*(n+(a/b if b else 0))/max(1,len(files))))
                    break
                except (OSError,ValueError):
                    if url==file["downloads"][-1]: raise
            else: raise ValueError("Mod sem endereço de download.")
            paths.add(rel)
        for prefix in ("overrides/","client-overrides/"):
            for entry in z.infolist():
                if entry.is_dir() or not entry.filename.startswith(prefix): continue
                rel=entry.filename[len(prefix):]
                dest=stage/managed(rel)
                dest.parent.mkdir(parents=True,exist_ok=True)
                with z.open(entry) as src,dest.open("wb") as out: shutil.copyfileobj(src,out)
                paths.add(rel)
    key=next(iter(extras),None)
    return (loaders[key],deps[key]) if key else None,sorted(paths)

def install(item,report,slot=1):
    mc=engine()
    base=DATA/("instances" if slot==1 else "instances-2")/slug(item["id"])
    runtime_dir=DATA/("runtime" if slot==1 else "runtime-2")
    base.mkdir(parents=True,exist_ok=True)
    game,backup,stage=base/"game",base/"previous",base/"staging"
    if backup.exists() and not game.exists(): backup.rename(game)
    old=read(game/"egc-instance.json",{})
    signature=[item[k] for k in ("minecraft","release","url","sha256")]
    if old.get("signature")==signature and (runtime_dir/"versions"/old["version"]/(old["version"]+".json")).is_file(): return game,old["version"],False
    if stage.exists(): shutil.rmtree(stage)
    if backup.exists(): shutil.rmtree(backup)
    if game.exists(): shutil.copytree(game,stage)
    else: stage.mkdir()
    for rel in old.get("managed",[]): (stage/managed(rel)).unlink(missing_ok=True)
    loader,paths=None,[]
    if item["url"]:
        archive=base/"download.mrpack"
        try:
            download(item["url"],archive,item["sha256"],"sha256",lambda a,b:report("Baixando modpack",10*a/b if b else None))
            loader,paths=prepare_pack(archive,stage,item["minecraft"],report)
        finally: archive.unlink(missing_ok=True)
    total=0
    label="Preparando Minecraft"
    def maximum(n):
        nonlocal total
        total=n
    def status(msg):
        nonlocal label
        label=str(msg)
        report(label,None)
    callbacks={"setStatus":status,"setMax":maximum,"setProgress":lambda n:report(label,min(99,65+34*n/total) if total else None)}
    runtime=str(runtime_dir)
    version=item["minecraft"]
    if loader:
        from minecraft_launcher_lib.mod_loader import get_mod_loader
        version=get_mod_loader(loader[0]).install(version,runtime,loader_version=loader[1],callback=callbacks)
    else: mc.install.install_minecraft_version(version,runtime,callback=callbacks)
    save(stage/"egc-instance.json",{"signature":signature,"version":version,"managed":paths})
    if game.exists(): game.rename(backup)
    try: stage.rename(game)
    except OSError:
        if backup.exists(): backup.rename(game)
        raise
    if backup.exists(): shutil.rmtree(backup)
    return game,version,True

def verify_entitlement(token,uuid):
    # Não confiar em dados de perfil enviados pelo cliente; consultar Minecraft Services.
    def query(path):
        req=Request("https://api.minecraftservices.com/"+path,headers={"Authorization":"Bearer "+token,"User-Agent":"EGC-Launcher"})
        try:
            with urlopen(req,timeout=15) as response: return json.load(response)
        except Exception:
            raise PermissionError("Não foi possível verificar a licença Minecraft.") from None
    ent=query("entitlements/mcstore")
    if not any(x.get("name") in ("game_minecraft","product_minecraft") for x in ent.get("items",[]) if isinstance(x,dict)):
        raise PermissionError("Licença Minecraft Java não verificada.")
    profile=query("minecraft/profile")
    if str(profile.get("id","")).replace("-","").lower()!=str(uuid).replace("-","").lower():
        raise PermissionError("Identidade Minecraft não corresponde à sessão.")

def launch(item,game,version,profile,token,ram,slot=1):
    mc=engine()
    if profile.get("mode") != "microsoft" or not re.fullmatch(r"[0-9a-fA-F]{32}",str(profile.get("uuid","" )).replace("-","")) or not token or token=="0":
        raise PermissionError("É necessária uma sessão Minecraft válida.")
    verify_entitlement(token,profile["uuid"])
    options={"username":profile["name"],"uuid":profile["uuid"],"token":token,"gameDirectory":str(game),"jvmArguments":[f"-Xmx{ram}G","-Xms512M"],"launcherName":"EGC Launcher","launcherVersion":VERSION}
    command=mc.command.get_minecraft_command(version,str(DATA/("runtime" if slot==1 else "runtime-2")),options)
    out=game/"logs"
    out.mkdir(exist_ok=True)
    with (out/"egc-launch.log").open("wb") as log:
        return subprocess.Popen(command,cwd=game,stdout=log,stderr=log,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))

def varint(value):
    buf=bytearray()
    while value>=128:
        buf.append((value&127)|128)
        value>>=7
    return bytes(buf)+bytes([value])

def readvar(stream):
    result=0
    for n in range(5):
        b=stream.read(1)
        if not b: raise EOFError()
        result|=(b[0]&127)<<(7*n)
        if not b[0]&128: return result
    raise ValueError("Resposta de status inválida.")

def ping(raw):
    if not raw: return {"status":"Sem endereço"}
    host,port=address(raw)
    try:
        with socket.create_connection((host,port),timeout=2.5) as sock, sock.makefile("rb") as stream:
            name=host.encode()
            body=b"\0"+varint(767)+varint(len(name))+name+struct.pack(">H",port)+b"\1"
            sock.sendall(varint(len(body))+body+b"\1\0")
            length=readvar(stream)
            if length>2097152 or readvar(stream)!=0: raise ValueError()
            size=readvar(stream)
            if size>length: raise ValueError()
            d=json.loads(stream.read(size))
            return {"status":"Online","online":d["players"]["online"],"max":d["players"]["max"],"version":str(d["version"]["name"])[:80]}
    except (OSError,EOFError,ValueError,KeyError): return {"status":"Offline"}

