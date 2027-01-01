import json
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile


DEFAULTS = {
    'language': 'ru',
    'seal': 'original',
    'volume': .65,
    'effects': True,
    'hints': True,
    'sensitivity': 40,
    'fullscreen': False,
    'ssr':False,
    'blur': True,
    'fps': 144, 'fov':90,
    'footsteps':'auto',
    'relief':'high', 'quality':'auto', 'textures':512, 'brightness':105, 'stats':False,
}


def load_settings(path):
    settings = DEFAULTS.copy()
    try:
        saved = json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError, RecursionError):
        return settings

    if not isinstance(saved, dict):
        return settings
    for key in ('effects', 'hints', 'fullscreen', 'blur', 'stats','ssr'):
        if isinstance(saved.get(key), bool):
            settings[key] = saved[key]
    if saved.get('language') in ('ru', 'en'):
        settings['language'] = saved['language']
    if saved.get('seal') in ('original', 'generated'):
        settings['seal'] = saved['seal']
    for key, allowed in [('relief',('off','medium','high')),('footsteps',('auto','on','off')),('quality', ('auto','low','medium','high')), ('textures',(256,512,1024)), ('brightness',(85,95,105,115,125,135))]:
        if saved.get(key) in allowed: settings[key]=saved[key]
    if type(saved.get('fov')) is int and saved['fov'] in range(60,111,5): settings['fov']=saved['fov']
    if type(saved.get('fps')) is int and saved['fps'] in (60, 120, 144, 165):
        settings['fps'] = saved['fps']
    for key, maximum, minimum in (('volume', 1, 0), ('sensitivity', 100, 1)):
        value = saved.get(key)
        if type(value) is int:
            settings[key] = max(minimum, min(maximum, value))
        elif type(value) is float and isfinite(value):
            settings[key] = max(minimum, min(maximum, value))
    return settings


def write_settings(path, settings):
    temporary = None
    try:
        with NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                prefix='.settings-', suffix='.tmp', delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(settings, handle, indent=2)
            handle.write('\n')
        temporary.replace(path)
    except OSError as exc:
        print('Could not save settings:', exc)
        return False
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
    return True
