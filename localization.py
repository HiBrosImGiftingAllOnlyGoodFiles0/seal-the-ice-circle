
"""Display translations while retaining source text for live language switching."""
from pathlib import Path
import re
from weakref import WeakKeyDictionary
from ursina import Text

_pairs = {}
for _row in (Path(__file__).parent / 'translations_ru.txt').read_text(encoding='utf-8').splitlines():
    if '|' in _row:
        _en, _ru = _row.split('|', 1)
        _pairs[_en.replace('\\n', '\n')] = _ru.replace('\\n', '\n')
        if _en.isupper() and len(_en) > 4:
            _pairs[_en.capitalize()] = _ru.capitalize()

_sources = WeakKeyDictionary()
_language = 'ru'
_original_property = Text.text
# Long phrases take priority, so a translated word cannot alter another phrase.
_pattern = re.compile('|'.join(
    (r'(?<![A-Za-z])' if key[0].isascii() and key[0].isalpha() else '')
    + re.escape(key)
    + (r'(?![A-Za-z])' if key[-1].isascii() and key[-1].isalpha() else '')
    for key in sorted(_pairs, key=len, reverse=True)
))


def translate(value):
    if _language == 'en' or not isinstance(value, str):
        return value
    if value == 'SEAL\nTHE ICE CIRCLE':
        return value
    if value.startswith('SEAL: THE ICE CIRCLE'):
        heading, _, rest = value.partition('\n')
        return heading + '\n' + _pattern.sub(lambda match: _pairs[match.group()], rest)
    return _pattern.sub(lambda match: _pairs[match.group()], value)


def _set_text(widget, source):
    _sources[widget] = source
    _original_property.fset(widget, translate(source))


def configure(language):
    global _language
    _language = language if language in ('ru', 'en') else 'ru'
    for widget, source in list(_sources.items()):
        if not widget.is_empty():
            _original_property.fset(widget, translate(source))


Text.text = property(_original_property.fget, _set_text, _original_property.fdel)


def source_text(widget):
    return _sources.get(widget, widget.text)
