"""Assemble a local working directory from a checkout. Standard library only."""
from pathlib import Path, PurePosixPath
import hashlib
import json
import shutil
import zipfile

root = Path(__file__).resolve().parents[1]
output = root / 'build' / 'engine'
manifest = root / 'source' / 'inputs.json'


def verify(name, expected):
    path = root / name
    with path.open('rb') as stream:
        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
    if actual != expected:
        raise ValueError(f'Checksum failed for {name}')


def prepare():
    if output.exists():
        raise FileExistsError(f'{output} already exists. Move it before preparing another build.')
    files = json.loads(manifest.read_text(encoding='utf-8'))
    for name, digest in files.items():
        verify(name, digest)
    shutil.copytree(root / 'source' / 'engine', output,
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    for folder in ('test', 'maps', 'lighting', 'zb/Textures', 'lod/Textures'):
        (output / folder).mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(root / 'models/A122-Geometry.zip') as archive:
        for record in archive.infolist():
            parts = PurePosixPath(record.filename).parts
            target = output.joinpath(*parts).resolve()
            if not target.is_relative_to(output) or target.suffix not in ('.npy', '.npz', '.json'):
                raise ValueError(f'Unexpected file {record.filename}')
            target.parent.mkdir(exist_ok=True, parents=True)
            with archive.open(record) as src, target.open('xb') as dst:
                shutil.copyfileobj(src, dst)
    for group, dest in [('high', 'zb/Textures'), ('low', 'lod/Textures'),
                        ('detail', 'maps'), ('lighting', 'lighting')]:
        for name in files:
            if name.startswith(f'textures/{group}/'):
                shutil.copyfile(root / name, output / dest / Path(name).name)
    shutil.copyfile(root / 'docs' / 'Blender-RU.txt', output / 'guide.txt')
    print(f'Prepared {output}')
    print('blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python build/engine/assemble.py')


if __name__ == '__main__':
    prepare()
