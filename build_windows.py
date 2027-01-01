"""Package only game resources. Build products live outside the Python source."""
from pathlib import Path
import json,subprocess,sys,zipfile,shutil,tempfile

base=Path(__file__).resolve().parent
tools=base.parent/'.seal-tools'/'win90emberrc'
def files():
    for directory in ('assets','resources'):
        for p in (base/directory).rglob('*'):
            if not p.is_file() or "archive019" not in p.parts and p.stem in {'freezer','fridge','tv','main_menu','noise_512','noise_1024'}:continue
            yield p
    yield base/'translations_ru.txt'

from windows_icon import create_icon, check_exe

def release():
    create_icon(base/'launcher')
    with zipfile.ZipFile(base.parent/'STIC_0.9.1_Python.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in [*files(),*(base/"launcher").glob("*"),*base.glob('*.py'),base/'README.md',base/'LICENSE',base/'what-is-launcher-directory.txt',base/'.gitignore',*(base/'docs').glob('*.png'),base/'NIGHT_SHIFT.bat',base/'LOST_MEMORIES.bat',base/'START_GAME.bat',base/'FIRE_SCENE.bat',base/'SECOND_NIGHT.bat',base/'requirements.txt',base/'INSTALL.txt']:
            z.write(p,Path('Seal 0.9.1 Beta Ember')/p.relative_to(base))
        assert not any(n.endswith(('.html','tv.obj','freezer.obj','fridge.obj')) and 'archive019' not in n for n in z.namelist())

def windows():
    global tools
    if tools.exists():
        tools=Path(tempfile.mkdtemp(prefix='win90b2-',dir=tools.parent))
    print('Windows build directory',tools,flush=True)
    stage=tools/'content'
    stage.mkdir(parents=True,exist_ok=True)
    for p in files():
        out=stage/p.relative_to(base);out.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(p,out)
    subprocess.run([sys.executable,'-m','PyInstaller','--onedir','--name','Seal','--specpath',str(tools),
        '--workpath',str(tools/'work'),'--distpath',str(tools/'portable'),'--log-level','WARN',
        '--icon',str(base/'launcher'/'icon.ico'),'--collect-data','ursina','--collect-data','panda3d','--collect-binaries','panda3d',
        '--exclude-module','scipy','--exclude-module','matplotlib','--exclude-module','pytest',
        '--exclude-module','IPython','--exclude-module','torch','--exclude-module','pandas',
        '--add-data',str(stage)+';.','--noupx',str(base/'main.py')],cwd=base,check=True)
    check_exe(tools/'portable'/'Seal'/'Seal.exe',base/'launcher'/'icon.ico')
    shutil.copyfile(base/'NIGHT_SHIFT.bat',tools/'portable'/'Seal'/'NIGHT_SHIFT.bat')
    shutil.copyfile(base/'LOST_MEMORIES.bat',tools/'portable'/'Seal'/'LOST_MEMORIES.bat')
    shutil.copyfile(base/'FIRE_SCENE.bat',tools/'portable'/'Seal'/'FIRE_SCENE.bat')
    shutil.copytree(base/'launcher',tools/'portable'/'Seal'/'launcher',dirs_exist_ok=True)
    manifest=tools/'portable'/'Seal'/'launcher'/'info.json'
    data=json.loads(manifest.read_text('utf8'))
    data['main-directory']='Seal.exe'
    manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
    shutil.copyfile(base/'LICENSE',tools/'portable'/'Seal'/'LICENSE')
    shutil.copyfile(base/'INSTALL.txt',tools/'portable'/'Seal'/'INSTALL.txt')
    shutil.copyfile(base/'SECOND_NIGHT.bat',tools/'portable'/'Seal'/'SECOND_NIGHT.bat')
    with zipfile.ZipFile(base.parent/'STIC_0.9.1_Windows.zip','w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for p in (tools/'portable'/'Seal').rglob('*'):
            if p.is_file() and p.name not in ('settings.json','second_morning.sav') and 'Panda3D-1.10' not in p.parts:
                z.write(p,p.relative_to(tools/'portable'))
if __name__=='__main__':
    release()
    if '--exe' in sys.argv:windows()

