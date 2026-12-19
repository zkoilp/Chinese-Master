from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
base=Path('windows')
with ZipFile('out/payload.zip','w',ZIP_DEFLATED) as z:
    files=[base/'runtime'/f for f in json.loads(Path('tools/runtime.json').read_text('utf-8-sig'))]
    files+=list((base/'src').glob('*'))+list(base.glob('*'))
    for f in files:
        if f.is_dir() or f.suffix=='.png': continue
        if not f.is_file() or f.suffix in ('.sqlite','.db','.key','.dpapi'):raise ValueError(f)
        z.write(f,f.relative_to(base))

