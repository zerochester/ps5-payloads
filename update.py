import hashlib
import json
import os
import pathlib
import urllib.request

UPSTREAM = "ItsJokerZz/nexHEN"
def get(url, *, api=False):
    headers = {"User-Agent": "ps5-payloads"}
    if api:
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        headers["Accept"] = "application/vnd.github+json"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=90) as response:
        return response.read()

release = json.loads(get(f"https://api.github.com/repos/{UPSTREAM}/releases/latest", api=True))
if release["draft"] or release["prerelease"]:
    raise ValueError("Not a stable release")
assets = [a for a in release["assets"] if a["name"].lower().endswith(".elf") and "ps5" in a["name"].lower() and "nexhen" in a["name"].lower()]
if len(assets) != 1:
    raise ValueError(f"Expected one PS5 ELF asset, found {len(assets)}")
asset = assets[0]
url = asset["browser_download_url"]
if not url.startswith(f"https://github.com/{UPSTREAM}/releases/download/"):
    raise ValueError("Unexpected download URL")
binary = get(url)
if not binary.startswith(b"\x7fELF") or len(binary) != asset["size"]:
    raise ValueError("Invalid ELF or size mismatch")
digest = hashlib.sha256(binary).hexdigest()
if asset.get("digest") and asset["digest"] != "sha256:" + digest:
    raise ValueError("Upstream digest mismatch")
entry = {
    "id": "nexhen-ps5", "name": "nexHEN", "filename": asset["name"],
    "url": url, "version": release["tag_name"],
    "last_update": release["published_at"][:10],
    "author": "ItsJokerZz", "category": "Homebrew",
    "description": "Check firmware compatibility before installing.",
    "source": f"https://github.com/{UPSTREAM}", "checksum": digest
}
path = pathlib.Path("payloads.json")
catalog = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"name": "Zerochester PS5 Payloads", "payloads": []}
for index, old in enumerate(catalog["payloads"]):
    if old["id"] == entry["id"]:
        catalog["payloads"][index] = entry
        break
else:
    catalog["payloads"].append(entry)
tmp = path.with_suffix(".tmp")
tmp.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
tmp.replace(path)
print("Catalog generated:", release["tag_name"])
