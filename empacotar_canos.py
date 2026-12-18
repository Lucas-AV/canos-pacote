"""Empacota os 6 modelos Blockbench (.bbmodel) dos canos num resource pack independente (namespace canos:).
Nao sobrescreve nenhum arquivo do namespace minecraft:, entao convive sem conflito com MestreDoCobre."""
import base64, hashlib, io, json, pathlib, shutil, zipfile
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
P = AQUI / 'pacote'
TIERS = ['cobre', 'ferro', 'ouro', 'esmeralda', 'diamante', 'netherite']

def wjson(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding='utf8', newline='\n')

def wimg(path, im):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)

def tex0(bb):
    return Image.open(io.BytesIO(base64.b64decode(bb['textures'][0]['source'].split(',')[1]))).convert('RGBA')

def elems(bb, grupos):
    por_id = {e['uuid']: e for e in bb['elements']}
    out = []
    for g in bb['outliner']:
        if g['name'] not in grupos:
            continue
        for u in g['children']:
            e = por_id[u]
            out.append({
                'name': e['name'],
                'from': e['from'],
                'to': e['to'],
                'faces': {k: {'uv': [v / 2 for v in f['uv']], 'texture': '#t'} for k, f in e['faces'].items()},
            })
    return out

if __name__ == '__main__':
    shutil.rmtree(P, ignore_errors=True)
    wjson(P / 'pack.mcmeta', {
        'pack': {
            'description': 'Canos 3D (6 tiers) - servidor Potatos',
            'pack_format': 97,
            'supported_formats': [46, 200],
            'min_format': 46,
            'max_format': 200,
        }
    })
    for t in TIERS:
        bb = json.loads((AQUI / f'cano_{t}.bbmodel').read_text(encoding='utf8'))
        tx = {'t': f'canos:block/cano_{t}', 'particle': f'canos:block/cano_{t}'}
        wimg(P / f'assets/canos/textures/block/cano_{t}.png', tex0(bb))
        for parte in ('centro', 'braco', 'extrator'):
            wjson(P / f'assets/canos/models/block/cano_{t}_{parte}.json', {
                'parent': 'minecraft:block/block',
                'textures': tx,
                'display': {'fixed': {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]}},
                'elements': elems(bb, {parte}),
            })
            wjson(P / f'assets/canos/items/cano_{t}_{parte}.json', {
                'model': {'type': 'minecraft:model', 'model': f'canos:block/cano_{t}_{parte}'}
            })
        braco_s = [
            dict(e, name=e['name'] + '_s',
                 **{'from': [e['from'][0], e['from'][1], 16 - e['to'][2]],
                    'to': [e['to'][0], e['to'][1], 16 - e['from'][2]]})
            for e in elems(bb, {'braco'})
        ]
        wjson(P / f'assets/canos/models/item/cano_{t}.json', {
            'parent': 'minecraft:block/block',
            'textures': tx,
            'elements': elems(bb, {'centro', 'braco'}) + braco_s,
        })
        wjson(P / f'assets/canos/items/cano_{t}.json', {
            'model': {'type': 'minecraft:model', 'model': f'canos:item/cano_{t}'}
        })

    zip_path = AQUI / 'Canos-java.zip'
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(P.rglob('*')):
            if f.is_file():
                zi = zipfile.ZipInfo(f.relative_to(P).as_posix(), (2026, 1, 1, 0, 0, 0))
                z.writestr(zi, f.read_bytes(), zipfile.ZIP_DEFLATED)
    sha1 = hashlib.sha1(zip_path.read_bytes()).hexdigest()
    print(f'Canos-java.zip ok | {zip_path.stat().st_size} bytes | sha1={sha1}')
