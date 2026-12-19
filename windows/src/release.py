"""Stable releases only. Trust the bundled public key, never a downloaded key."""
from pathlib import Path
import hashlib, json, os, re, subprocess, tempfile, urllib.request

ROOT=Path(__file__).resolve().parents[1]
VERSION=(ROOT/'src/VERSION').read_text('utf-8-sig').strip()
REPO='https://github.com/zkoilp/Chinese-Master'
API='https://api.github.com/repos/zkoilp/Chinese-Master/releases/latest'
LIMIT=256*1024*1024

def version(text):
    if not re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}(?:\+[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*)?',text):
        raise ValueError('Требуется стабильная версия')
    return tuple(map(int,text.split('+')[0].split('.')))

def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Chinese-Master/'+VERSION})
    r=urllib.request.urlopen(req,timeout=18)
    if not r.url.startswith('https://'):
        r.close()
        raise ValueError('HTTPS')
    return r

def latest():
    with fetch(API) as r:data=json.loads(r.read(1024*1024))
    tag=data['tag_name']
    if data['draft'] or data['prerelease'] or not tag.startswith('v'):raise ValueError(tag)
    version(tag[1:])
    return tag[1:],(data.get('body') or '')[:16000]

def verify(path,v):
    manifest=path.with_suffix('.exe.sha256')
    sig=path.with_suffix('.exe.sig')
    subprocess.run([str(ROOT/'Verify.exe'),str(manifest),str(sig)],check=True,
                   timeout=15,creationflags=subprocess.CREATE_NO_WINDOW)
    with path.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    if manifest.read_text('ascii').strip()!=digest+'  Chinese-Master-'+v+'-x64.exe':
        raise ValueError('Неверная контрольная сумма или версия')

def download(home,v,report):
    if version(v)<=version(VERSION):raise ValueError(v)
    name='Chinese-Master-'+v+'-x64.exe'
    base=REPO+'/releases/download/v'+v+'/'+name
    folder=home/'updates'
    folder.mkdir(exist_ok=True)
    job=Path(tempfile.mkdtemp(dir=folder))
    path=job/name
    try:
        for ext in ('.sha256','.sig',''):
            with fetch(base+ext) as r,(job/(name+ext)).open('xb') as f:
                total=int(r.headers.get('Content-Length',0))
                cap=4096 if ext else LIMIT
                if total>cap:raise ValueError('Размер')
                last=-1
                while chunk:=r.read(256*1024):
                    if f.tell()+len(chunk)>cap:raise ValueError('Размер')
                    f.write(chunk)
                    if not ext and total:
                        percent=min(99,f.tell()*100//total)
                        if percent!=last:report(percent)
                        last=percent
                if not f.tell() or total and total!=f.tell():raise EOFError()
        verify(path,v)
        report(100)
        return path
    except Exception:
        import shutil
        shutil.rmtree(job,ignore_errors=True)
        raise

