#!/usr/bin/env python3
"""Extract every LuaSourceContainer from a .rbxlx place file into a Rojo-shaped src/ tree.

Why a parser instead of Rojo: Rojo syncs disk -> Studio. Getting *existing* Studio code onto disk
needs a read of the DataModel, and Studio offers no scriptable file export (assistant HTTP is
allowlisted, and Roblox blocks localhost from game servers). One manual "Save As -> .rbxlx" produces
XML we can read deterministically. Run this after each such save.

Usage:
    python .rojo/extract.py "C:/path/Playtest1.rbxlx" [--dry-run]
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src"

SERVICE_DIRS = {
    "ServerScriptService": "server",
    "ReplicatedStorage": "shared",
    "ServerStorage": "server_storage",
    "StarterGui": "startergui",
    "StarterPlayer": "client",
    "ReplicatedFirst": "replicated_first",
}
SUFFIX = {"Script": ".server.luau", "LocalScript": ".client.luau", "ModuleScript": ".luau"}
# Containers that exist only as folders in the DataModel; no file, just a directory.
FOLDER_LIKE = {
    "Folder", "Configuration", "Model",
    # StarterPlayer's holders are classes of their own but act as folders in the tree.
    "StarterPlayerScripts", "StarterCharacterScripts", "StarterCharacter",
}


def prop(item: ET.Element, name: str) -> str | None:
    for p in item.findall("./Properties/*"):
        if p.get("name") == name:
            return p.text or ""
    return None


def walk(item: ET.Element, service: str, path: list[str], dry: bool, stats: dict) -> None:
    klass = item.get("class") or ""
    name = prop(item, "Name") or ""
    if not name:
        return
    if name in (".", "..") or "/" in name or "\\" in name:
        sys.stderr.write(f"skip unsafe name {name!r}\n")
        return

    here = path + [name]
    if klass in SUFFIX:
        # Folders in the path contribute directories; the script contributes a suffixed file.
        target = OUT / SERVICE_DIRS[service] / Path(*path) / (name + SUFFIX[klass])
        source = prop(item, "Source") or ""
        stats["scripts"] += 1
        stats["bytes"] += len(source.encode("utf-8"))
        if not dry:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, encoding="utf-8")
        else:
            print(f"  {klass:13} {target.relative_to(OUT.parent)}  ({len(source)} bytes)")
        path = here  # scripts can contain children in theory
    elif klass in FOLDER_LIKE:
        if not dry:
            (OUT / SERVICE_DIRS[service] / Path(*here)).mkdir(parents=True, exist_ok=True)
        path = here

    for child in item.findall("./Item"):
        walk(child, service, path, dry, stats)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    if not args:
        print(__doc__)
        return 2
    place = Path(args[0])
    if not place.exists():
        sys.stderr.write(f"not found: {place}\n")
        return 2

    root = ET.parse(place).getroot()
    stats = {"scripts": 0, "bytes": 0, "services": 0}
    for service_item in root.findall("./Item"):
        sname = prop(service_item, "Name") or ""
        if sname not in SERVICE_DIRS:
            continue
        stats["services"] += 1
        for child in service_item.findall("./Item"):
            walk(child, sname, [], dry, stats)

    print(
        f"{'would write' if dry else 'wrote'} {stats['scripts']} scripts "
        f"({stats['bytes'] / 1024:.0f} KiB) across {stats['services']} services -> {OUT}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
