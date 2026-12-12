"""Reassemble the original files and publish verified, missing assets."""
import hashlib
import json
import mmap
import os
from pathlib import Path
import subprocess
import time
import zlib
from concurrent.futures import ThreadPoolExecutor

def publish(entry):
    name, (_, size, digest, parts) = entry
    if existing.get(name) == 'sha256:' + digest:
        return
    output = Path('output') / name
    with output.open('wb') as stream:
        for index, start, length, compressed in parts:
            data = buffers[index][start:start+length]
            stream.write(zlib.decompress(data) if compressed else data)
    assert output.stat().st_size == size
    assert hashlib.sha256(output.read_bytes()).hexdigest() == digest
    for delay in [0, 8, 35, 65]:
        time.sleep(delay)
        command = ['gh','release','upload','albums-v1',str(output)]
        if subprocess.run(command).returncode == 0:
            output.unlink()
            print(name, flush=True)
            return
    raise RuntimeError(name)

if __name__ == '__main__':
    Path('output').mkdir(exist_ok=True)
    manifest = json.loads(Path('bundles.json').read_text())
    existing = {asset['name']:asset['digest'] for page in json.loads(subprocess.check_output(
        ['gh','api','--paginate','--slurp','repos/sswinston/-/releases/479276936/assets?per_page=100'])) for asset in page}
    buffers = []
    for file in sorted(Path('archive').glob('bundle*.bin')):
        with file.open('rb') as stream:
            buffers.append(mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ))
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(publish,manifest.items()))
