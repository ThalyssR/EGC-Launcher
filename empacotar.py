"""Reempacota a base 0.1.6/0.1.7 com runtime e binários existentes (não compila C#)."""
import argparse,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
from common import VERSION
CLIENT=['common.py','desktop.py','memory.py','hub.py','social_service.py','mascot.py','game.py','updates.py','overlay.py','lifecycle.py','multi.py','voicebridge.py','tray.ps1','launcher.pyw','encerrar.pyw','Encerrar-EGC.cmd','Iniciar.cmd','Preparar Minecraft.cmd','community.json','catalog.json','requirements.txt','LICENSE','README.md','ALTERACOES-0.1.10.txt']
def put(z,base,name):
 p=base/name
 if p.is_dir():
  for x in p.rglob('*'):
   if x.is_file() and '__pycache__' not in x.parts:z.write(x,x.relative_to(base))
 else:z.write(p,name)
def main():
 parser=argparse.ArgumentParser();parser.add_argument('base_windows',type=Path,help='Pasta extraída com python, native e EXE original');parser.add_argument('--out',type=Path,default=ROOT/'dist');a=parser.parse_args();a.out.mkdir(exist_ok=True,parents=True)
 for kind in ('Windows','Atualizacao'):
  with zipfile.ZipFile(a.out/f'EGC-Launcher-{kind}-{VERSION}.zip','w',zipfile.ZIP_DEFLATED) as z:
   for n in CLIENT+['web']:put(z,ROOT,n)
   put(z,a.base_windows,'native')
   if kind=='Windows':
    for n in ('python','EGC Launcher.exe'):put(z,a.base_windows,n)
if __name__=='__main__':main()
