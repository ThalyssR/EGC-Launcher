"""Prepare only the Store staging directory. Never modify the EXE distribution."""
import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ('common.py','desktop.py','editorial.py','game.py','httpdiag.py','hub.py','social_service.py','mascot.py','instancezip.py','survival.py',
         'launcher.pyw','lifecycle.py','presence.py','memory.py','multi.py','overlay.py','updates.py',
         'voicebridge.py','catalog.json','community.json','tray.ps1','requirements.txt','LICENSE')
DLLS = ('Microsoft.Web.WebView2.Core.dll','Microsoft.Web.WebView2.WinForms.dll','WebView2Loader.dll','NOTICE.txt')


def version_at(root):
    m = re.search(r'^VERSION\s*=\s*[\"\'](\d+)\.(\d+)\.(\d+)[\"\']', (root/'common.py').read_text(encoding='utf-8-sig'), re.M)
    if not m:
        raise ValueError('VERSION invalida em common.py')
    a,b,c = map(int,m.groups())
    # Major zero is not allowed for Store package versions. Offset ALL majors by one.
    if not (0 <= a < 65535 and 0 <= b <= 65535 and 0 <= c <= 65535):
        raise ValueError('VERSION fora dos limites MSIX')
    return f'{a}.{b}.{c}', f'{a+1}.{b}.{c}.0'


def replace_once(path, old, new):
    text = path.read_text(encoding='utf-8-sig')
    if text.count(old) != 1:
        raise ValueError(f'Formato mudou em {path.name}; revisar adaptacao Store antes de compilar: {old[:70]}')
    path.write_text(text.replace(old,new,1), encoding='utf-8')


def replace_between(path, first, next_marker, replacement):
    text = path.read_text(encoding='utf-8-sig')
    if text.count(first) != 1 or text.count(next_marker) != 1:
        raise ValueError(f'Formato mudou em {path.name}; revisar adaptacao Store: {first}')
    a = text.index(first)
    b = text.index(next_marker, a + len(first))
    path.write_text(text[:a] + replacement + text[b:], encoding='utf-8')


def adapt(stage):
    # Do not use active.json or load a different launcher from AppData.
    (stage/'launcher.pyw').write_text('''import os, sys, traceback
from pathlib import Path
base = Path(__file__).resolve().parent
data = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "EGCLauncher-Store"
os.environ["EGC_DATA"] = str(data)
os.environ["EGC_BASE"] = str(base)
sys.path.insert(0, str(base))
try:
    import desktop
    desktop.main()
except Exception:
    data.mkdir(parents=True, exist_ok=True)
    (data/"startup-error.txt").write_text(traceback.format_exc(), encoding="utf-8")
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, f"Consulte {data/'startup-error.txt'}", "EGC Launcher", 16)
''',encoding='utf-8')
    # Defense in depth: the Store edition never applies GitHub launcher updates.
    (stage/'updates.py').write_text('''def latest(repo):
    return None

def apply(info, progress):
    raise PermissionError("As atualizacoes do launcher sao gerenciadas pela Microsoft Store.")
''',encoding='utf-8')
    desktop = stage/'desktop.py'
    replace_between(desktop, 'def startup(enabled):', 'def protect(value,decode=False):',
                    'def startup(enabled):\n    return  # Managed by the Store edition; no Run key.\n\n')
    replace_once(desktop, "        self.settings.pop('discordPresence',None)", "        self.settings['startup']=False\n        self.settings.pop('discordPresence',None)")
    replace_once(desktop, '                if "startup" in d: startup(bool(d["startup"]))', '                if d.get("startup"): os.startfile("ms-settings:startupapps")\n                if "startup" in d: d={**d,"startup":False}')
    replace_between(desktop, '        if action=="check-update":', '        raise ValueError("Operação desconhecida.")',
                    '        if action=="check-update":\n            return {"version": None, "store": True}\n        if action=="update":\n            raise PermissionError("Atualize pela Microsoft Store.")\n')
    # Keep the ordinary UI unchanged outside the staged Store edition.
    html = stage/'web/index.html'
    replace_once(html, '<label><input type="checkbox" data-pref="startup"> Iniciar com o Windows</label>', '<label hidden><input type="checkbox" data-pref="startup" disabled> Iniciar com o Windows</label>')
    replace_once(html, '<button class="secondary" id="checkUpdate">Verificar atualização</button>', '<button class="secondary" id="checkUpdate" disabled>Atualizações pela Microsoft Store</button>')
    js = stage/'web/app.js'
    replace_once(js, "$('version').textContent='v'+state.version+(state.channel==='dev'?' DEV':'')", "$('version').textContent='v'+state.version+' STORE'")
    replace_once(stage/"web/studio.js", "Abra o EGC automaticamente ao entrar no computador.", "Escolha Sim para abrir as opções de Inicialização do Windows e ativar o EGC Launcher.")
    # Prevent a missing packaged dependency from triggering a remote pip installation.
    game = stage/'game.py'
    replace_once(game, '    if private.is_dir() and str(private) not in sys.path: site.addsitedir(str(private))', '    # Store: only use the bundled Python dependencies.')
    replace_between(game, 'def _prepare_engine(report):', 'PARALLEL_MIN =',
                    'def _prepare_engine(report):\n    raise ValueError("Motor ausente. Repare o EGC pela Microsoft Store.")\n\n')


def prepare(root, runtime, stage):
    cfg = json.loads((root/'community.json').read_text(encoding='utf-8-sig'))
    if cfg.get('releaseChannel') != 'public' or cfg.get('releaseRepository') != 'ThalyssR/EGC-Launcher':
        raise ValueError('Use somente o EGC Launcher Oficial.')
    v, store_v = version_at(root)
    if stage.exists():
        raise ValueError('A pasta de staging deve ser nova.')
    if not (runtime/'pythonw.exe').is_file():
        raise ValueError('Runtime Python sem pythonw.exe')
    stage.mkdir(parents=True)
    for f in FILES:
        shutil.copy2(root/f,stage/f)
    shutil.copytree(root/'web',stage/'web',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (stage/'native').mkdir()
    for f in DLLS:
        shutil.copy2(root/'native'/f,stage/'native'/f)
    shutil.copy2(root/'native/egc-skins.jar',stage/'native/egc-skins.jar')
    shutil.copytree(runtime,stage/'python',ignore=shutil.ignore_patterns('__pycache__','*.pyc','.git'))
    # Docs, headers, development library files and scripts are not used at runtime.
    for name in ('Doc','include','libs','Scripts'):
        p = stage/'python'/name
        if p.is_dir(): shutil.rmtree(p)
    shutil.copytree(root/'store/Assets',stage/'Assets')
    manifest=(root/'store/AppxManifest.xml').read_text(encoding='utf-8')
    (stage/'AppxManifest.xml').write_text(manifest.replace('__STORE_VERSION__',store_v),encoding='utf-8')
    adapt(stage)
    return v, store_v


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--runtime',type=Path,required=True)
    parser.add_argument('--stage',type=Path,required=True)
    args=parser.parse_args()
    v,store_v=prepare(ROOT,args.runtime.resolve(),args.stage.resolve())
    print(f'EGC {v} | MSIX {store_v}')
