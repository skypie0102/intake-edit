"""Pack full RGBA PNG frames into a lossless, verified animated WebP.

Run with Python 3 + Pillow/libwebp: FRAME_DIR OUTPUT.webp FPS. Decodes every
frame and requires exact alpha and visible RGB equality before replacing the output.
RGB under fully transparent pixels is ignored because it cannot affect display.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,json,os,sys
from PIL import Image
if len(sys.argv)!=4:raise ValueError('Pass frame directory, output WebP, and fps')
folder,output=map(lambda p:Path(p).resolve(),sys.argv[1:3]);fps=float(sys.argv[3])
paths=sorted(folder.glob('[0-9][0-9][0-9].png'))
if not paths or not 0<fps<=1000:raise ValueError('Expected numbered PNGs and positive fps')
frames=[]
for path in paths:
    with Image.open(path) as image:frames.append(image.convert('RGBA'))
if any(f.size!=frames[0].size for f in frames):raise ValueError('Frame dimensions differ')
def visible_bytes(image):
    data=bytearray(image.tobytes())
    for i in range(0,len(data),4):
        if data[i+3]==0:data[i:i+3]=b'\0\0\0'
    return bytes(data)
output.parent.mkdir(parents=True,exist_ok=True)
durations=[round((i+1)*1000/fps)-round(i*1000/fps) for i in range(len(frames))]
with TemporaryDirectory(prefix='webp-verified-',dir=output.parent) as temp:
    candidate=Path(temp)/'candidate.webp'
    frames[0].save(candidate,format='WEBP',save_all=True,append_images=frames[1:],lossless=True,
                   quality=100,method=4,duration=durations,loop=0,exact=True,minimize_size=False)
    with Image.open(candidate) as decoded:
        if decoded.n_frames!=len(frames):raise ValueError(f'Expected {len(frames)} frames; got {decoded.n_frames}')
        for i,reference in enumerate(frames):
            decoded.seek(i);actual=decoded.convert('RGBA')
            if visible_bytes(actual)!=visible_bytes(reference):raise ValueError(f'Visible pixel mismatch in frame {i+1}; no output replaced')
    os.replace(candidate,output)
report={'frames':len(frames),'size':frames[0].size,'fps_requested':fps,'durations_ms':durations,
        'verification':'alpha and nontransparent RGB match every source PNG exactly',
        'frame_visible_sha256':[hashlib.sha256(visible_bytes(frame)).hexdigest() for frame in frames],
        'webp_sha256':hashlib.sha256(output.read_bytes()).hexdigest()}
proof=output.with_name(output.name+'.validation.json');proof.write_text(json.dumps(report,indent=2)+'\n')
print('VERIFIED_WEBP',output,'frames',len(frames),'size',frames[0].size,'fps_requested',fps,flush=True)
