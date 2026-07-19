#!/usr/bin/env python3
"""Erzeugt include/WebAppAssets.gen.h aus webpage/manifest.json und
webpage/icon-192.png (PWA-Manifest und App-Icon als PROGMEM-Daten).

Aufruf aus dem Repo-Root:  python3 tools/gen_webapp_assets.py
"""

import json
import pathlib

MANIFEST = pathlib.Path("webpage/manifest.json")
ICON = pathlib.Path("webpage/icon-192.png")
DST = pathlib.Path("include/WebAppAssets.gen.h")


def c_bytes(data: bytes, per_line: int = 12) -> str:
    lines = []
    for i in range(0, len(data), per_line):
        chunk = ", ".join(f"0x{b:02X}" for b in data[i:i + per_line])
        lines.append("    " + chunk + ",")
    return "\n".join(lines).rstrip(",")


def main() -> None:
    manifest = json.dumps(json.loads(MANIFEST.read_text()),
                          separators=(",", ":"), ensure_ascii=False)
    manifest_bytes = manifest.encode()
    icon = ICON.read_bytes()
    DST.write_text(f"""// AUTOGENERIERT von tools/gen_webapp_assets.py — nicht von Hand editieren.
// PWA-Manifest und App-Icon fuer die Weboberflaeche.
#pragma once

#include <pgmspace.h>
#include <stdint.h>

#define SIZE_OF_WEBAPP_MANIFEST {len(manifest_bytes)}
const char webappManifest[] PROGMEM = {{
{c_bytes(manifest_bytes)}}};

#define SIZE_OF_WEBAPP_ICON {len(icon)}
const char webappIcon[] PROGMEM = {{
{c_bytes(icon)}}};
""")
    print(f"OK: {DST} ({len(manifest_bytes)} B Manifest, {len(icon)} B Icon)")


if __name__ == "__main__":
    main()
