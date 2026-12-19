"""Reproduce the audited subset of CPython and Qt from pinned archives."""
from pathlib import Path
import hashlib, urllib.request, json, zipfile, tempfile
base=Path(__file__).resolve().parents[1]
def digest(b):return hashlib.sha256(b).hexdigest()
dest=base/'windows/runtime'
with tempfile.TemporaryDirectory() as temp:
    archives=[]
    for i,url in enumerate(json.loads((base/'tools/archives.json').read_text())):
        file=Path(temp)/str(i)
        urllib.request.urlretrieve(url,file)
        archives.append(zipfile.ZipFile(file))
    for name,expected in json.loads((base/'tools/runtime.json').read_text()).items():
        target=dest/name
        if target.exists() and digest(target.read_bytes())==expected:continue
        for z in archives:
            if name in z.namelist() and digest(data:=z.read(name))==expected:
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(data)
                break
        else:raise ValueError(name)

    for archive in archives:archive.close()
