#!/usr/bin/env python3
"""
Scans images/session_XX/ folders and writes data/images.json
Usage:
    python make_manifest.py            # just build the manifest
    python make_manifest.py --rename   # also rename images to 001.jpg, 002.jpg, ... (recommended)
Run it again whenever you add / change images.
"""
import os, re, sys, json

BASE = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE, 'images')
OUT = os.path.join(BASE, 'data', 'images.json')
EXTS = ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.avif')


def nat(name):
    # natural sort: numbers inside the name are compared as numbers
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', name)]


def main():
    rename = '--rename' in sys.argv
    if not os.path.isdir(IMG_DIR):
        sys.exit('ERROR: folder "images" not found next to this script.')

    manifest = {}
    for d in sorted(os.listdir(IMG_DIR), key=nat):
        p = os.path.join(IMG_DIR, d)
        m = re.fullmatch(r'session[_\- ]?(\d+)', d, re.I)
        if not m or not os.path.isdir(p):
            continue
        files = sorted((f for f in os.listdir(p) if f.lower().endswith(EXTS)), key=nat)
        if not files:
            continue

        if rename:
            width = max(3, len(str(len(files))))
            tmp = []
            for i, f in enumerate(files):          # phase 1: temp names (avoid collisions)
                t = '__tmp_%d%s' % (i, os.path.splitext(f)[1].lower())
                os.rename(os.path.join(p, f), os.path.join(p, t))
                tmp.append(t)
            files = []
            for i, t in enumerate(tmp, 1):         # phase 2: final names
                n = str(i).zfill(width) + os.path.splitext(t)[1]
                os.rename(os.path.join(p, t), os.path.join(p, n))
                files.append(n)

        manifest[str(int(m.group(1)))] = {'dir': d, 'files': files}
        print('session %s: %d images' % (int(m.group(1)), len(files)))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(manifest, fh, ensure_ascii=False, separators=(',', ':'))
    print('OK -> data/images.json  (%d sessions)' % len(manifest))


if __name__ == '__main__':
    main()
