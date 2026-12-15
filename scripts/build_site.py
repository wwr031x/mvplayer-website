from pathlib import Path
import re
import time
import urllib.request

BASE = "https://4kjch59a1jkev.doubao.link/app/app_17m0vemj1yc/"
ROOT = Path(__file__).resolve().parents[1]


def fetch(url: str) -> bytes:
    last_error = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "MVPlayer-Website-Builder/1.0"},
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            if attempt < 2:
                time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_error}")


html = fetch(BASE).decode("utf-8", "replace")
start = html.find("<meta charset")
if start < 0:
    raise SystemExit("Original website meta charset marker was not found")

html = html[start:]
html = re.sub(r"\s+data-inspector-id=\"[^\"]*\"", "", html)
html = re.sub(r"<base\s+href=\"[^\"]*\"\s*>", "", html, flags=re.I)
html = re.sub(
    r"((?:src|href)\s*=\s*[\"'])/app/app_17m0vemj1yc/",
    r"\1" + BASE,
    html,
    flags=re.I,
)
# Keep images/video loadable from the published Doubao runtime instead of
# downloading several megabytes into GitHub Actions.
html = re.sub(
    r"((?:src|href)\s*=\s*[\"'])assets/",
    r"\1" + BASE + "assets/",
    html,
    flags=re.I,
)
html = re.sub(
    r"(url\(\s*[\"']?)assets/",
    r"\1" + BASE + "assets/",
    html,
    flags=re.I,
)

if not html.lstrip().lower().startswith("<!doctype"):
    html = "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n" + html

(ROOT / "index.html").write_text(html, encoding="utf-8")
print(f"index.html: {len(html.encode('utf-8'))} bytes")
print("asset URLs are rewritten to the public Doubao runtime")
