"""Exercise the distribution from a working directory outside the repository."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def installed(tmp_path_factory):
    work = tmp_path_factory.mktemp("validator-install")
    source = work / "source"
    source.mkdir()
    for name in ("tokenpak_tip_validator", "schemas"):
        shutil.copytree(ROOT / name, source / name, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("pyproject.toml", "LICENSE", "README.md", "capability-catalog.json"):
        shutil.copy2(ROOT / name, source / name)
    dist = work / "dist"
    dist.mkdir()
    subprocess.run(
        [
            sys.executable, "-I", "-c",
            "from setuptools.build_meta import build_wheel\n"
            "build_wheel('../dist')",
        ],
        cwd=source,
        check=True,
        timeout=90,
    )
    wheel, = dist.glob("*.whl")
    site = work / "installed"
    with zipfile.ZipFile(wheel) as package:
        package.extractall(site)
    return site


def invoke(installed, script, *, override=None):
    env = os.environ.copy()
    env.pop("TOKENPAK_REGISTRY_ROOT", None)
    if override is not None:
        env["TOKENPAK_REGISTRY_ROOT"] = str(override)
    prelude = f"import sys\nsys.path.insert(0, {str(installed)!r})\n"
    return subprocess.run(
        [sys.executable, "-I", "-c", prelude + script],
        cwd=installed.parent,
        env=env,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    ).stdout


def test_wheel_reports_distribution_version(installed):
    invoke(installed, """
from importlib.metadata import version
import tokenpak_tip_validator as tip
assert tip.__version__ == version("tokenpak-tip-validator")
""")


def test_wheel_contains_registry_inputs(installed):
    data = installed / "tokenpak_tip_validator" / "_data"
    files = [ROOT / "capability-catalog.json", *(ROOT / "schemas").rglob("*.json")]
    for source in files:
        assert (data / source.relative_to(ROOT)).read_bytes() == source.read_bytes()
    assert not (installed / "schemas").exists()


def test_wheel_schema_and_profile_checks(installed):
    caps = json.loads((ROOT / "test_vectors/golden/tip-proxy.json").read_text())["_capabilities"]
    invoke(installed, f"caps = {caps!r}\n" + """
from tokenpak_tip_validator import validate_against, validate_profile
from tokenpak_tip_validator.schema import _SCHEMA_PATHS, load_schema
for name in _SCHEMA_PATHS:
    assert load_schema(name)["$id"]
assert validate_profile("tip-proxy", capabilities=caps).ok
assert not validate_profile("tip-proxy", capabilities=[]).ok
assert validate_against("compatibility", {"tip_version_range": "==TIP-1.0"}).ok
assert not validate_against("compatibility", {}).ok
""")


def test_explicit_registry_overrides_bundled_schemas(installed, tmp_path):
    folder = tmp_path / "schemas" / "tip"
    folder.mkdir(parents=True)
    (folder / "compatibility.schema.json").write_text('{"title":"local schema"}', encoding="utf-8")
    result = invoke(
        installed,
        "from tokenpak_tip_validator.schema import load_schema\n"
        "print(load_schema('compatibility')['title'])",
        override=tmp_path,
    )
    assert result.strip() == "local schema"
