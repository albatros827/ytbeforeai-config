#!/usr/bin/env python3
"""Validate config.json against the YTbeforeAi remote-config schema.

Run locally before committing:  python3 scripts/validate.py
"""
import json
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = ROOT / "config.json"

errors: list[str] = []

def err(msg: str) -> None:
    errors.append(msg)

try:
    data = json.loads(CFG.read_text())
except json.JSONDecodeError as e:
    print(f"config.json is not valid JSON: {e}")
    sys.exit(1)

if not isinstance(data, dict):
    err("top-level must be an object")

schema = data.get("schemaVersion")
if not isinstance(schema, int):
    err("schemaVersion: required, must be integer")
elif schema != 1:
    err(f"schemaVersion: only 1 is currently supported (got {schema})")

if "killSwitch" in data and not isinstance(data["killSwitch"], bool):
    err("killSwitch: must be boolean")

if "message" in data and data["message"] is not None and not isinstance(data["message"], str):
    err("message: must be string or null")

if "minExtensionVersion" in data and not isinstance(data["minExtensionVersion"], str):
    err("minExtensionVersion: must be string")

adapters = data.get("adapters", {})
if not isinstance(adapters, dict):
    err("adapters: must be object")
else:
    for name, cfg in adapters.items():
        if not isinstance(cfg, dict):
            err(f"adapters.{name}: must be object")
            continue
        if "enabled" in cfg and not isinstance(cfg["enabled"], bool):
            err(f"adapters.{name}.enabled: must be boolean")
        for field in ("itemSelector", "textSelector"):
            if field in cfg and cfg[field] is not None and not isinstance(cfg[field], str):
                err(f"adapters.{name}.{field}: must be string or null")

if errors:
    print("config.json failed schema validation:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)

print(f"config.json OK (schemaVersion={schema})")
