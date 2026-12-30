"""Package archi_party/ into dist/archi_party.apworld. Standard library only: ``python build_apworld.py``."""
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "archi_party"
OUTPUT = ROOT / "dist" / "archi_party.apworld"

# The packaged manifest also carries Archipelago's own apworld format version.
manifest = json.loads((SOURCE / "archipelago.json").read_text(encoding="utf-8"))
manifest.update(version=7, compatible_version=7)

OUTPUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as apworld:
    for path in sorted(SOURCE.rglob("*")):
        relative = path.relative_to(SOURCE)
        if path.suffix not in (".py", ".md") or relative.parts[0] == "test":
            continue
        apworld.write(path, f"archi_party/{relative.as_posix()}")
    apworld.writestr("archi_party/archipelago.json", json.dumps(manifest, indent=2))

print(f"Built {OUTPUT} (version {manifest['world_version']})")
