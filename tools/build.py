# 뽑아 둔 화면(PNG)으로 slides.pdf, rehearsal.html, preview.jpg 를 다시 만든다.
# 쓰는 법: python tools/build.py <화면 폴더>
# 필요한 것: pymupdf, pillow
import base64
import io
import json
import os
import sys

import pymupdf
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
shots = sys.argv[1]
slides = json.load(open(root + '/slides.json', encoding='utf-8'))

# 화면 → JPEG
jpgs = []
for s in slides:
    im = Image.open(f"{shots}/s{s['n']:02d}.png").convert('RGB')
    assert im.size == (1920, 1080), im.size
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=92, subsampling=0, optimize=True)
    jpgs.append(buf.getvalue())

# 발표용 PDF: 노트 없이 화면만
doc = pymupdf.open()
for b in jpgs:
    page = doc.new_page(width=960, height=540)
    page.insert_image(page.rect, stream=b)
doc.set_metadata({'title': '피어스 세미나'})
doc.save(root + '/slides.pdf', garbage=3, deflate=True)
doc.close()

# 리허설: 지금 있는 rehearsal.html 을 틀로 쓰고 그림과 노트만 바꾼다
h = open(root + '/rehearsal.html', encoding='utf-8').read()
a = h.index('const data=') + len('const data=')
z = h.index('];\nconst el=') + 1
data = json.loads(h[a:z])
assert len(data) == len(slides)
for d, s, b in zip(data, slides, jpgs):
    d['notes'] = s['notes'][len('발표 노트\n'):].split('\n자료')[0]
    d['img'] = base64.b64encode(b).decode()
open(root + '/rehearsal.html', 'w', encoding='utf-8', newline='').write(h[:a] + json.dumps(data, ensure_ascii=False) + h[z:])

# 한눈에 보기
w, hh, gap, cols = 320, 180, 6, 7
rows = (len(jpgs) + cols - 1) // cols
sheet = Image.new('RGB', (cols * w + (cols - 1) * gap, rows * hh + (rows - 1) * gap), (60, 60, 60))
for i, b in enumerate(jpgs):
    sheet.paste(Image.open(io.BytesIO(b)).resize((w, hh), Image.LANCZOS), ((i % cols) * (w + gap), (i // cols) * (hh + gap)))
sheet.save(root + '/preview.jpg', quality=88)

print({f: os.path.getsize(root + '/' + f) for f in ('slides.pdf', 'rehearsal.html', 'preview.jpg')})
