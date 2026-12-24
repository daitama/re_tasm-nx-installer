"""Adds a version of the port to release/manifest.json, for the page's version picker (lib/versions.js).

    py -3.14 tools/add_version.py --nro <the released NRO> --version 1.1.0 [--keep 4]

For a new NRO with the shaders of the one release/ was made for (the usual case): the shader list, the pipeline list and
the settings file are then shared, and only the NRO's SHA-256 and size are new. Its shader package is compared with
release/<nro>'s; another one stops this: run tools/make_release.py then, which starts the list again.
The NRO must be the file of the port's GitHub release v<version>, byte for byte: .github/workflows/pages.yml takes it from
there for the site. It is copied to nro/<version>/ and, when the newest, to release/ (both never in git), for local tests.
--keep: the newest versions the page offers. The site holds each one's NRO (172 MB) and GitHub Pages allows 1 GB.
"""
import argparse
import hashlib
import json
import os
import shutil
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join(ROOT, 'release')


def order(version):
    return [int(n) for n in version.split('.')]


def shader_package(nro):
    """The NRO's GLSL package (lib/nro.js) up to its texts: the dictionary and the table of names, places and sizes."""
    at = nro.find(b'BDKG')
    while at >= 0:
        if at + 32 <= len(nro):
            version, count, dictionary, table, data = struct.unpack_from('<5I', nro, at + 4)
            if version == 1 and 0 < count <= 100000 and 32 + dictionary <= table <= 64 + dictionary and \
                    table + 56 * count <= data < len(nro) - at:
                return count, nro[at:at + data]
        at = nro.find(b'BDKG', at + 1)
    sys.exit('the NRO has no GLSL package')


def put_version(manifest, version, nro, keep):
    """The version in the manifest's list (in place of the same one), and the newest in the builds' own fields."""
    old = manifest.get('versions') or [{'version': manifest['version'], 'nro_sha256': manifest['builds'][0]['nro_sha256'],
                                        'nro_size': manifest['builds'][0]['nro_size']}]
    new = {'version': version, 'nro_sha256': hashlib.sha256(nro).hexdigest(), 'nro_size': len(nro)}
    versions = sorted([v for v in old if v['version'] != version] + [new], key=lambda v: order(v['version']), reverse=True)
    versions = versions[:keep]
    for build in manifest['builds']:
        build.update(nro_sha256=versions[0]['nro_sha256'], nro_size=versions[0]['nro_size'])
    rest = {k: v for k, v in manifest.items() if k not in ('version', 'versions')}
    return {'version': versions[0]['version'], 'versions': versions, **rest}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--nro', required=True)
    ap.add_argument('--version', required=True)
    ap.add_argument('--keep', type=int, default=4)
    a = ap.parse_args()
    path = os.path.join(REL, 'manifest.json')
    manifest = json.load(open(path, encoding='utf-8'))
    name = manifest['builds'][0]['nro']
    nro = open(a.nro, 'rb').read()
    have = os.path.join(REL, name)
    if not os.path.exists(have):
        sys.exit(f'release/{name} is needed, to compare the shaders with: copy the newest listed version there')
    count, package = shader_package(nro)
    if package != shader_package(open(have, 'rb').read())[1]:
        sys.exit("this NRO's shaders are not release/'s: run tools/make_release.py for it")
    manifest = put_version(manifest, a.version, nro, a.keep)
    if a.version not in [v['version'] for v in manifest['versions']]:
        sys.exit(f'{a.version} is older than the {a.keep} versions kept')
    folder = os.path.join(ROOT, 'nro', a.version)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), 'wb') as f:
        f.write(nro)
    with open(os.path.join(folder, name + '.sha256'), 'w', encoding='ascii', newline='\n') as f:
        f.write(hashlib.sha256(nro).hexdigest() + '\n')
    if a.version == manifest['version']:
        shutil.copyfile(os.path.join(folder, name), have)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(manifest, f, indent=2)
        f.write('\n')
    print(f'{count:,} shaders, the same as release/\'s')
    for v in manifest['versions']:
        print(f'  v{v["version"]:8} {v["nro_size"]:>12,} bytes  {v["nro_sha256"][:16]}')


if __name__ == '__main__':
    main()
