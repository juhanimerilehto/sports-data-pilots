"""Verify the contents of the local distribution or an extracted, unchanged source release.
Uses the Python 3.10+ standard library. Run without -O. No downloads, writes or extraction.
"""
from pathlib import Path, PurePosixPath
import argparse, base64, csv, hashlib, io, json, posixpath, re, zipfile
from collections import Counter
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'release'
SUMS = 'SHA256SUMS.txt'
VERSION = json.loads((ROOT/'.zenodo.json').read_bytes())['version']
PROJECT = 'Sports-Data-Pilots-' + VERSION
counts = Counter()
errors = []

def sha(b):
    return hashlib.sha256(b).hexdigest()

def clean(path):
    assert isinstance(path, str) and path
    parts = PurePosixPath(path).parts
    assert parts and not {'..','_work','.git','.env','node_modules','__pycache__'}.intersection(parts), path
    assert not path.startswith('/') and '\\' not in path and ':' not in path
    assert all(v not in ('','.','..') for v in path.split('/')), path
    return path

def expected(b):
    d = {}
    for line in b.decode('utf-8-sig').splitlines():
        digest, name = line.split('  ',1)
        assert re.fullmatch('[a-f0-9]{64}',digest) and name not in d, name
        d[clean(name)] = digest
    assert d and len(d) == len({p.casefold() for p in d}), 'Ambiguous filenames'
    return d

def check_sums(files):
    compare = expected(files[SUMS])
    assert set(compare) == set(files) - {SUMS}, set(compare) ^ (set(files)-{SUMS})
    for name,digest in compare.items():
        assert files[name] and sha(files[name]) == digest, name
        counts['hashes'] += 1

def read_local(where):
    result = {SUMS:(where/SUMS).read_bytes()}
    for name in expected(result[SUMS]):
        p = where/name
        assert p.resolve().is_relative_to(where.resolve()), name
        result[name] = p.read_bytes()
    check_sums(result)
    return result

def archive(blob,root):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names = z.namelist()
        assert len(names)==len(set(names))
        assert all(clean(n).startswith(root+'/') for n in names)
        assert all(not e.is_dir() and e.external_attr>>16==0o100644 for e in z.infolist())
        files = {n[len(root)+1:]:z.read(n) for n in names}
    check_sums(files)
    counts['zip'] += 1
    return files

def check_html(name,data):
    # All runtime code is embedded. The scripts must match their declared integrity values.
    markup = data.decode('utf-8')
    assert markup.count('<script>') == markup.count('</script>') == 1, name
    before,rest = markup.split('<script>')
    script = rest.split('</script>')[0]
    hash64 = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    for elem in ["default-src 'none'", "script-src 'sha256-"+hash64+"'", "connect-src 'none'"]:
        assert elem in before,(name,elem)
    assert not re.search(r'<(?:script|img|link)\b[^>]*(?:src|href)="(?:https?:)?//',before),name
    counts['offline HTML checks'] += 1

def readme(name,blob,files):
    s=blob.decode('utf-8-sig')
    if name in ('README.md','README.en.md'):
        for term in ('Juhani Merilehto','MIT','CITATION.cff'):
            assert term in s,(name,term)
    candidates=re.findall(r'\[[^\]\n]*\]\(([^)\n]+)\)',s)
    candidates+=re.findall(r'<(?:img|a)\b[^>]*(?:src|href)="([^"]+)"',s)
    for link in candidates:
        target = urlsplit(link.strip().split(' ')[0])
        if target.scheme in ('https','http','mailto'):
            continue
        if not target.path:
            continue
        file=posixpath.normpath(posixpath.join(posixpath.dirname(name),unquote(target.path)))
        if file not in files and not any(k.startswith(file.rstrip('/')+'/') for k in files):
            errors.append((name,link,file))
        counts['local documentation links']+=1

def check_tree(files):
    for name,data in files.items():
        if name.endswith('.md'):
            readme(name,data,files)
        if name.endswith('.html') and name.startswith('guide/'):
            check_html(name,data)
        if name.endswith('.json'):
            json.loads(data)
        if name.endswith(('.md','.txt','.js','.cjs','.py','.html','.json','.csv','.cff')):
            if private.search(data):
                errors.append(('Check local values in',name))
    assert b'MIT License' in files['LICENSE']
    assert b'license: MIT' in files['CITATION.cff']
    assert ('version: "'+VERSION+'"').encode() in files['CITATION.cff']
    counts['source distributions']+=1

# Spot checks for accidentally copied workstation details, private material or obsolete release labels.
private=re.compile(rb'(?i)(?:[A-Z]:[\\/]+(?:CODEX|Users)[\\/]+|[\\/]\.codex[\\/]|0\.2\.0-preview|github_pat_[A-Za-z0-9_]{40,}|gh[pousr]_[A-Za-z0-9]{32,}|-----BEGIN [A-Z ]*PRIVATE KEY----)')

def suite(tree):
    check_tree(tree)
    spec=json.loads(tree['sports_data_pilots/catalog.json'])
    assert [s['id'] for s in spec]==list(range(1,21))
    assert json.loads(tree['.zenodo.json'])['license']=='MIT'
    wheel=tree['release/sports_data_pilots-'+VERSION+'-py3-none-any.whl']
    with zipfile.ZipFile(io.BytesIO(wheel)) as z:
        record='sports_data_pilots-'+VERSION+'.dist-info/RECORD'
        rows=list(csv.reader(io.StringIO(z.read(record).decode())))
        assert {k[0] for k in rows}==set(z.namelist())
        for name,value,size in rows:
            if name==record:
                assert not value and not size
                continue
            b=z.read(clean(name))
            assert int(size)==len(b) and value=='sha256='+base64.urlsafe_b64encode(hashlib.sha256(b).digest()).decode().rstrip('=')
        for k in ('__init__.py','__main__.py','catalog.json'):
            assert z.read('sports_data_pilots/'+k)==tree['sports_data_pilots/'+k],k
        for item in spec:
            key=item['key']
            pilot='pilots/'+key+'/'
            assert z.read('sports_data_pilots/models/'+key+'.py')==tree[pilot+key+'.py']
            assert tree[pilot+'LICENSE']==tree['LICENSE']
            for required in ('test_model.py','test_example.py','benchmark.py','results.json','inputs.sha256','README.md','pyproject.toml'):
                assert pilot+required in tree
            counts['pilots']+=1
    for ext in ('.pdf','.pptx','.html'):
        assert 'guide/Sports-Data-Pilots'+ext in tree

def distribution():
    name=PROJECT+'.zip'
    blob=(DIST/name).read_bytes()
    checks=expected((DIST/(name+'.sha256')).read_bytes())
    assert checks=={name:sha(blob)}
    tree=archive(blob,PROJECT)
    suite(tree)
    for k,data in tree.items():
        if k!=SUMS:
            assert data==(ROOT/k).read_bytes(),k
    counts['same as source files']=len(tree)-1

def main():
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extracted',action='store_true',help='Check the untouched extracted source tree only')
    if parser.parse_args().extracted:
        suite(read_local(ROOT))
    else:
        distribution()
    if errors:
        raise ValueError(f"{len(errors)} issue(s). First 20 are {errors[:20]}")
    print('PASS',dict(counts))
if __name__=='__main__':
    main()
