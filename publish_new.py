import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

pages = json.loads(subprocess.check_output(['gh','api','--paginate','--slurp','repos/sswinston/-/releases/479276936/assets?per_page=100']))
published = {a['name']:a['digest'] for page in pages for a in page}
for manifest in Path('deliveries').glob('*/manifest.json'):
    item = json.loads(manifest.read_text())
    name = item['name']
    if published.get(name) == 'sha256:' + item['sha256']:
        continue
    if not name.isascii() or not name.replace('-','').replace('.','').replace('_','').isalnum() or name in published:
        raise ValueError(name)
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / name
        digest = hashlib.sha256()
        with target.open('wb') as stream:
            for part in sorted(manifest.parent.glob('*.part')):
                data = part.read_bytes()
                digest.update(data)
                stream.write(data)
        if digest.hexdigest() != item['sha256']:
            raise ValueError('Incomplete file')
        subprocess.run(['gh','release','upload','albums-v1',str(target)],check=True)
