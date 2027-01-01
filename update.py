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
# Garlic Worker: update only the PS5 release asset and keep other entries intact.
try:
    garlic_repo = "earthonion/garlic-worker"
    garlic_release = json.loads(get(f"https://api.github.com/repos/{garlic_repo}/releases/latest", api=True))
    if garlic_release["draft"] or garlic_release["prerelease"]:
        raise ValueError("Not a stable Garlic Worker release")
    garlic_assets = [a for a in garlic_release["assets"] if a["name"] == "garlic-worker-ps5.elf"]
    if len(garlic_assets) != 1:
        raise ValueError(f"Expected one Garlic Worker PS5 ELF, found {len(garlic_assets)}")
    garlic_asset = garlic_assets[0]
    garlic_url = garlic_asset["browser_download_url"]
    if not garlic_url.startswith(f"https://github.com/{garlic_repo}/releases/download/"):
        raise ValueError("Unexpected Garlic Worker download URL")
    garlic_binary = get(garlic_url)
    if not garlic_binary.startswith(b"\x7fELF") or len(garlic_binary) != garlic_asset["size"]:
        raise ValueError("Invalid Garlic Worker ELF or size mismatch")
    garlic_digest = hashlib.sha256(garlic_binary).hexdigest()
    if garlic_asset.get("digest") and garlic_asset["digest"] != "sha256:" + garlic_digest:
        raise ValueError("Garlic Worker upstream digest mismatch")
    garlic_entry = {
        "id": "garlic-worker-ps5", "name": "Garlic Worker", "filename": garlic_asset["name"],
        "url": garlic_url, "version": garlic_release["tag_name"],
        "last_update": garlic_release["published_at"][:10],
        "author": "earthonion", "category": "Utilities & Tools",
        "description": "PS5 save processing worker for garlicsaves.com.",
        "source": f"https://github.com/{garlic_repo}", "checksum": garlic_digest
    }
    for index, old in enumerate(catalog["payloads"]):
        if old["id"] == garlic_entry["id"]:
            catalog["payloads"][index] = garlic_entry
            break
    else:
        catalog["payloads"].append(garlic_entry)
    print("Garlic Worker:", garlic_release["tag_name"])
except Exception as exc:
    print(f"::warning::Garlic Worker update skipped; previous entry preserved: {exc}")

# OpenLeonidaMenu: full player menu only (never the developer base).
try:
    leonida_repo = "jamesst20/OpenLeonidaMenu"
    leonida_release = json.loads(get(f"https://api.github.com/repos/{leonida_repo}/releases/latest", api=True))
    if not leonida_release["tag_name"].endswith("-menu"):
        leonida_releases = json.loads(get(f"https://api.github.com/repos/{leonida_repo}/releases?per_page=30", api=True))
        leonida_release = max(
            (r for r in leonida_releases if not r["draft"] and not r["prerelease"] and r["tag_name"].endswith("-menu")),
            key=lambda r: r["published_at"]
        )
    if leonida_release["draft"] or leonida_release["prerelease"]:
        raise ValueError("Not a stable full menu release")
    leonida_assets = [a for a in leonida_release["assets"] if a["name"].lower().startswith("openleonidamenu") and a["name"].lower().endswith(".elf")]
    if len(leonida_assets) != 1:
        raise ValueError(f"Expected one OpenLeonidaMenu ELF, found {len(leonida_assets)}")
    leonida_asset = leonida_assets[0]
    leonida_url = leonida_asset["browser_download_url"]
    if not leonida_url.startswith(f"https://github.com/{leonida_repo}/releases/download/"):
        raise ValueError("Unexpected OpenLeonidaMenu download URL")
    leonida_binary = get(leonida_url)
    if not leonida_binary.startswith(b"\x7fELF") or len(leonida_binary) != leonida_asset["size"]:
        raise ValueError("Invalid OpenLeonidaMenu ELF or size mismatch")
    leonida_digest = hashlib.sha256(leonida_binary).hexdigest()
    if leonida_asset.get("digest") and leonida_asset["digest"] != "sha256:" + leonida_digest:
        raise ValueError("OpenLeonidaMenu upstream digest mismatch")
    leonida_entry = {
        "id": "openleonidamenu", "name": "OpenLeonidaMenu", "filename": leonida_asset["name"],
        "url": leonida_url, "version": leonida_release["tag_name"],
        "last_update": leonida_release["published_at"][:10],
        "author": "jamesst20", "category": "Games",
        "description": "Full story-mode menu for Miami Simulator 6 on PS5. Single player only.",
        "source": f"https://github.com/{leonida_repo}", "checksum": leonida_digest
    }
    for index, old in enumerate(catalog["payloads"]):
        if old["id"] == leonida_entry["id"]:
            catalog["payloads"][index] = leonida_entry
            break
    else:
        catalog["payloads"].append(leonida_entry)
    print("OpenLeonidaMenu:", leonida_release["tag_name"])
except Exception as exc:
    print(f"::warning::OpenLeonidaMenu update skipped; previous entry preserved: {exc}")

tmp = path.with_suffix(".tmp")
tmp.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
tmp.replace(path)
print("Catalog generated:", release["tag_name"])
