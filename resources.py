import hashlib,json,urllib.request as net,zipfile,io,shutil,os
from pathlib import Path
dest=Path('sound')
dest.mkdir(exist_ok=True)
def fetch(url,expected=''):
    req=net.Request(url,headers={'User-Agent':'Minecraft Shorts Studio assets'})
    with net.urlopen(req,timeout=40) as response: data=response.read()
    if expected:assert hashlib.sha1(data).hexdigest()==expected
    return data
info=json.loads(fetch('https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'))
build=next(x for x in info["versions"] if x["id"]=="26.3")
version=json.loads(fetch(build['url'],build['sha1']))
client=version['downloads']['client']
index=version['assetIndex']
resources=json.loads(fetch(index['url'],index['sha1']))['objects']
with zipfile.ZipFile(io.BytesIO(fetch(client['url'],client['sha1']))) as z:
    Path('font.png').write_bytes(z.read('assets/minecraft/textures/font/ascii.png'))
    Path('items').mkdir(exist_ok=True)
    for n in ['diamond','oak_planks','oak_boat']:
        kind='block' if n=='oak_planks' else 'item'
        Path('items/'+n+'.png').write_bytes(z.read(f'assets/minecraft/textures/{kind}/{n}.png'))
for key,v in resources.items():
    if not key.startswith('minecraft/sounds/') or not key.endswith('.ogg'):continue
    short=key[17:-4]
    if "'"+short+"'" not in Path('build_audio.py').read_text():continue
    h=v['hash']
    file=dest/(short+'.ogg')
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_bytes(fetch('https://resources.download.minecraft.net/'+h[:2]+'/'+h,h))
print(len(list(dest.rglob('*.ogg'))),'sound effects')
