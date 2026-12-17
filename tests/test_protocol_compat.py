"""Compatibility tests for TokenPak Protocol (TPK-1.0) schema mirror and validator rename."""

from __future__ import annotations

import importlib
import json
import sys
import warnings
from pathlib import Path

REGISTRY_ROOT = Path(__file__).resolve().parent.parent


def test_protocol_schemas_mirror_tip_schemas_and_use_protocol_ids():
    tip_dir = REGISTRY_ROOT / "schemas" / "tip"
    proto_dir = REGISTRY_ROOT / "schemas" / "protocol"
    tip_files = sorted(p.name for p in tip_dir.glob("*.json"))
    proto_files = sorted(p.name for p in proto_dir.glob("*.json"))
    assert proto_files == tip_files

    for name in proto_files:
        doc = json.loads((proto_dir / name).read_text(encoding="utf-8"))
        if "$id" in doc:
            assert "/schemas/protocol/" in doc["$id"]


def test_tip_validator_shim_emits_deprecation_and_forwards_to_protocol_validator():
    for mod_name in list(sys.modules):
        if mod_name == "tokenpak_tip_validator" or mod_name.startswith("tokenpak_tip_validator."):
            sys.modules.pop(mod_name, None)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        tip_v = importlib.import_module("tokenpak_tip_validator")
        tip_schema = importlib.import_module("tokenpak_tip_validator.schema")

    dep_msgs = [str(w.message) for w in caught if issubclass(w.category, DeprecationWarning)]
    assert any("tokenpak_protocol_validator" in m for m in dep_msgs)

    proto_v = importlib.import_module("tokenpak_protocol_validator")
    proto_schema = importlib.import_module("tokenpak_protocol_validator.schema")
    assert tip_schema is proto_schema
    assert dir(proto_v) == [a for a in dir(proto_v)]
    assert tip_v.schema is proto_v.schema


def test_no_stale_integration_protocol_wording():
    for rel in (
        "README.md",
        "pyproject.toml",
        "schemas/tip/README.md",
        "schemas/protocol/README.md",
        "tokenpak_protocol_validator/README.md",
    ):
        txt = (REGISTRY_ROOT / rel).read_text(encoding="utf-8")
        assert "TokenPak Integration Protocol" not in txt, rel
