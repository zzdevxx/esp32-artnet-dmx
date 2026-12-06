#!/usr/bin/env python3
"""Verify SHA-256 byte parity between esp32-artnet-dmx/firmware & schematics and zzluxora-thesis."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THESIS_ROOT = ROOT.parent / "zzluxora-thesis"


def sha256_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_pair(dir_a: Path, dir_b: Path, label: str, prefix: str | None = None) -> list[str]:
    errs: list[str] = []
    if not dir_a.is_dir():
        return [f"{label}: missing source dir {dir_a}"]
    if not dir_b.is_dir():
        print(f"[SKIP] {label}: sibling repo dir not present ({dir_b})")
        return []
    def _selected(d: Path) -> dict[str, Path]:
        return {
            p.name: p
            for p in sorted(d.iterdir())
            if p.is_file() and (prefix is None or p.name.startswith(prefix))
        }

    files_a = _selected(dir_a)
    files_b = _selected(dir_b)
    for name in sorted(set(files_a) | set(files_b)):
        if name not in files_a:
            errs.append(f"{label}: {name} missing in {dir_a}")
        elif name not in files_b:
            errs.append(f"{label}: {name} missing in {dir_b}")
        else:
            ha, hb = sha256_bytes(files_a[name]), sha256_bytes(files_b[name])
            if ha != hb:
                errs.append(f"{label}: SHA-256 mismatch on {name} ({ha[:12]} != {hb[:12]})")
            else:
                print(f"[OK] {label}/{name}: {ha[:16]}...")
    return errs


def main() -> int:
    errors: list[str] = []
    firmware_dir = ROOT / "firmware"
    txt_sources = sorted(firmware_dir.glob("artnet_dmx_v*.txt")) if firmware_dir.is_dir() else []
    ino_files = sorted(firmware_dir.glob("*.ino")) if firmware_dir.is_dir() else []
    if ino_files:
        errors.append(f"firmware/ must hold txt sources only, found: {[p.name for p in ino_files]}")
    if not txt_sources:
        errors.append("Missing firmware/artnet_dmx_v*.txt source")
    else:
        latest = txt_sources[-1]
        print(f"[OK] txt-only firmware source, latest revision: {latest.name} ({sha256_bytes(latest)[:16]}...)")

    errors.extend(
        check_pair(ROOT / "firmware", THESIS_ROOT / "artnet_projects", "firmware", prefix="artnet_dmx_")
    )
    errors.extend(check_pair(ROOT / "schematics", THESIS_ROOT / "image_references" / "hardware_schematics_hd", "schematics"))

    if errors:
        for e in errors:
            print(f"[FAIL] {e}")
        return 1
    print("[PASS] Firmware and schematic parity verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
