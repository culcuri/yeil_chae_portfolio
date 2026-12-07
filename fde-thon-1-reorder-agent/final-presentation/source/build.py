"""src.html -> 단일 파일 HTML. Pretendard를 쓰인 글자만 잘라 woff2 data URI로 내장한다."""
import base64, io, os, sys
from fontTools import subset
from fontTools.ttLib import TTFont

src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
chars = ''.join(sorted(set(html) | set('0123456789.,+−-%억장일건배개/→ ·')))
css = []
for w, name in ((400, 'Regular'), (600, 'SemiBold'), (700, 'Bold')):
    f = TTFont(os.path.expanduser(f'~/Library/Fonts/Pretendard-{name}.ttf'))
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']
    s = subset.Subsetter(opt); s.populate(text=chars); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    css.append("@font-face{font-family:Pretendard;font-weight:%d;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}"
               % (w, base64.b64encode(b.getvalue()).decode()))
assert '/*FONTS*/' in html
open(out, 'w', encoding='utf-8').write(html.replace('/*FONTS*/', '\n'.join(css)))
print('OK', out, os.path.getsize(out), 'bytes', len(chars), 'glyph chars')
