"""Build the single collection archive from the curated paths listed in tools/release-files.txt."""
from pathlib import Path
import argparse
import hashlib
import sys
import zipfile
from verify_release import ROOT, DIST, PROJECT, SUMS, clean, distribution, errors


def main():
    if not __debug__:
        raise RuntimeError('Run without python -O')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Check the ZIP and every release asset after building')
    opts=parser.parse_args()
    names=(ROOT/'tools/release-files.txt').read_text('utf-8-sig').splitlines()
    if sorted(names)!=names or len(set(names))!=len(names) or SUMS in names:
        raise ValueError('The release file list must be sorted and unique.')
    files={}
    for name in names:
        path=ROOT/clean(name)
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(ROOT):
            raise ValueError(name)
        files[name]=path.read_bytes()
    files[SUMS]=''.join(hashlib.sha256(b).hexdigest()+'  '+n+'\n' for n,b in files.items()).encode()
    DIST.mkdir(exist_ok=True,parents=True)
    file=DIST/(PROJECT+'.zip')
    with zipfile.ZipFile(file,'w') as archive:
        for name,value in sorted(files.items()):
            item=zipfile.ZipInfo(PROJECT+'/'+name,(2027,1,1,0,0,0))
            item.create_system=3
            item.external_attr=0o100644<<16
            archive.writestr(item,value,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    (file.parent/(file.name+'.sha256')).write_bytes((digest+'  '+file.name+'\n').encode())
    print(file.name,len(names),'files and checksums,',file.stat().st_size,'bytes',flush=True)
    if opts.check:
        distribution()
        if errors:raise ValueError(errors[:10])
        print('ZIP contents, checksums and documentation links verified.')


if __name__=='__main__':
    main()
