from pathlib import Path
import re
import shutil
import urllib.request

BASE = "https://4kjch59a1jkev.doubao.link/app/app_17m0vemj1yc/"
ROOT = Path(__file__).resolve().parents[1]


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "MVPlayer-Website-Builder/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


html = fetch(BASE).decode("utf-8", "replace")
start = html.find("<meta charset")
if start < 0:
    raise SystemExit("Original website meta charset marker was not found")

html = html[start:]
html = re.sub(r"\s+data-inspector-id=\"[^\"]*\"", "", html)
html = re.sub(r"<base\s+href=\"[^\"]*\"\s*>", "", html, flags=re.I)
html = re.sub(
    r"((?:src|href)\s*=\s*[\"'])/app/app_17m0vemj1yc/",
    r"\1./",
    html,
    flags=re.I,
)

if not html.lstrip().lower().startswith("<!doctype"):
    html = "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n" + html

asset_paths = set(
    re.findall(
        r"(?:src|href)\s*=\s*[\"'](assets/[^\"'?#]+)",
        html,
        flags=re.I,
    )
)
asset_paths.update(
    re.findall(
        r"url\(\s*[\"']?(assets/[^\"')?#]+)",
        html,
        flags=re.I,
    )
)

for asset in sorted(asset_paths):
    dest = ROOT / asset
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(fetch(BASE + asset))
    print(f"asset {asset}: {dest.stat().st_size} bytes")

(ROOT / "index.html").write_text(html, encoding="utf-8")
print(f"index.html: {len(html.encode('utf-8'))} bytes")
