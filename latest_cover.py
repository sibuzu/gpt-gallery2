"""Maintain a stable latest-image cover for the gallery index."""
import json
from pathlib import Path
from PIL import Image, ImageOps


def update_latest(root: Path, items: list[dict], *, chronological: bool = False) -> None:
    manifest_path = root / 'latest-manifest.json'
    current = {str(item['src']) for item in items}
    if not current:
        raise RuntimeError('Cannot create latest cover: gallery has no images')
    previous = json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else {}
    old_paths = set(previous.get('images', []))
    added = current - old_paths
    if chronological:
        # Gallery 1 and 5 supply items ordered by their persisted addition time.
        latest = str(items[0]['src'])
    elif old_paths and added:
        # A batch has no finer-grained ordering; choose consistently.
        latest = sorted(added)[-1]
    elif previous.get('latest') in current:
        latest = previous['latest']
    else:
        latest = sorted(current)[-1]
    manifest = {'latest': latest, 'images': sorted(current)}
    content = json.dumps(manifest, ensure_ascii=False, indent=2) + '\n'
    if not manifest_path.exists() or manifest_path.read_text(encoding='utf-8') != content:
        manifest_path.write_text(content, encoding='utf-8')
    with Image.open(root / latest) as source:
        image = ImageOps.exif_transpose(source).convert('RGB')
        image.thumbnail((720, 900))
        image.save(root / 'latest.webp', 'WEBP', quality=82, method=6)
    print(f'Latest cover: {latest}')
