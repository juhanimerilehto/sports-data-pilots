"""Build the bilingual, offline pilot guide using the local implementations."""
from pathlib import Path
import base64
import hashlib
import json
import sys
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "guide"
sys.path.insert(0, str(ROOT))

from sports_data_pilots import catalog, demo, run


def b64(data):
    return base64.b64encode(data).decode('ascii')


def main():
    categories = [0, 1, 0, 2, 1, 0, 1, 1, 3, 3, 1, 1, 1, 1, 3, 3, 2, 3, 3, 1]
    cards = catalog()
    translations = json.loads((ROOT / 'tools/finnish.json').read_bytes())
    with zipfile.ZipFile(GUIDE / 'Sports-Data-Pilots.pptx') as deck:
        for item, category in zip(cards, categories, strict=True):
            i = item['id']
            rels = ET.fromstring(deck.read(f'ppt/slides/_rels/slide{i+1}.xml.rels'))
            image, = [r.attrib['Target'].lstrip('/') for r in rels if r.attrib['Type'].endswith('/image')]
            item['image'] = 'data:image/jpeg;base64,' + b64(deck.read(image))
            item['category'] = category
            item['translations'] = translations[str(i)]
            item['sample'] = demo(i)
            item['output'] = run(i, item['sample'])
    payload = json.dumps(cards, ensure_ascii=False, separators=(',', ':'), allow_nan=False,
                         default=lambda x: x.tolist()).replace('<', '\\u003c')
    template = (ROOT / 'tools/guide-template.html').read_text('utf-8')
    content = template.replace('/*DATA*/null', payload)
    code = content.split('<script>', 1)[1].split('</script>', 1)[0].encode()
    html = content.replace('%%HASH%%', b64(hashlib.sha256(code).digest()))
    out = GUIDE / 'Sports-Data-Pilots.html'
    out.write_bytes(html.encode())
    print('Built', out.name, len(cards), 'examples,', out.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
