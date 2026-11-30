"""Verify a WebP's frame hashes against its pack_verified_webp sidecar.

Usage: python verify_webp_frames.py PREVIEW.webp [PREVIEW.webp ...]
Requires Pillow/libwebp. This checks file/frame integrity, not 3D animation.
"""
from pathlib import Path
import hashlib,json,sys
from PIL import Image
if len(sys.argv)<2:raise ValueError('Pass one or more preview WebP paths')
def visible_bytes(image):
    data=bytearray(image.convert('RGBA').tobytes())
    for i in range(0,len(data),4):
        if data[i+3]==0:data[i:i+3]=b'\0\0\0'
    return bytes(data)
for name in sys.argv[1:]:
    preview=Path(name).resolve();proof=json.loads(preview.with_name(preview.name+'.validation.json').read_text())
    assert hashlib.sha256(preview.read_bytes()).hexdigest()==proof['webp_sha256'],preview
    with Image.open(preview) as image:
        assert image.n_frames==proof['frames'] and list(image.size)==proof['size'],preview
        for i,want in enumerate(proof['frame_visible_sha256']):
            image.seek(i);assert hashlib.sha256(visible_bytes(image)).hexdigest()==want,(preview,i)
    print('WEBP_VERIFIED',preview,'frames',proof['frames'],flush=True)
