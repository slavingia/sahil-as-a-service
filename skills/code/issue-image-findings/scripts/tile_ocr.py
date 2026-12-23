#!/usr/bin/env python3
"""Download image attachments from a GitHub issue (authenticated), tile them, OCR each tile.

usage: tile_ocr.py <issue-number> [--repo owner/name] [--out /tmp/issue-img]
Requires: gh (authenticated), Pillow. OCR: `tesseract` if present, else macOS Vision via pyobjc.
"""
import argparse, json, os, re, subprocess, sys, shutil
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("issue"); ap.add_argument("--repo"); ap.add_argument("--out", default="/tmp/issue-img")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
cmd = ["gh", "issue", "view", a.issue, "--json", "body,comments"] + (["--repo", a.repo] if a.repo else [])
data = json.loads(subprocess.check_output(cmd))
text = data["body"] + "\n".join(c["body"] for c in data["comments"])
urls = sorted(set(re.findall(r"https://github\.com/user-attachments/assets/[A-Za-z0-9-]+", text)))
token = subprocess.check_output(["gh", "auth", "token"]).decode().strip()

def ocr(path):
    if shutil.which("tesseract"):
        return subprocess.run(["tesseract", path, "-", "--psm", "6"], capture_output=True, text=True).stdout
    try:
        import Vision, Quartz  # type: ignore
        from Foundation import NSURL
        img = Quartz.CIImage.imageWithContentsOfURL_(NSURL.fileURLWithPath_(path))
        h = Vision.VNImageRequestHandler.alloc().initWithCIImage_options_(img, None)
        req = Vision.VNRecognizeTextRequest.alloc().init(); h.performRequests_error_([req], None)
        return "\n".join(r.topCandidates_(1)[0].string() for r in req.results())
    except Exception as e:
        return f"[no OCR available: {e}]"

report = []
for i, u in enumerate(urls):
    f = os.path.join(a.out, f"asset{i}")
    # The header goes in on stdin (-K -) so the token never shows up in `ps`.
    subprocess.run(["curl", "-sSL", "-K", "-", "-o", f, u], check=True, text=True,
                   input=f'header = "Authorization: token {token}"\n')
    kind = subprocess.check_output(["file", "-b", f]).decode()
    if not re.search(r"PNG|JPEG|GIF|WebP", kind):
        report.append(f"## {u}\nnot an image: {kind.strip()}\n"); continue
    im = Image.open(f).convert("RGB"); W, H = im.size
    th, step = 950, 950 - 80
    for n, y in enumerate(range(0, H, step)):
        tile = im.crop((0, y, W, min(H, y + th)))
        tp = os.path.join(a.out, f"asset{i}_tile{n}.png"); tile.save(tp)
        report.append(f"## {u} tile {n} (y={y})\n{ocr(tp)}\n")
open(os.path.join(a.out, "callouts.txt"), "w").write("\n".join(report))
print(os.path.join(a.out, "callouts.txt"))
