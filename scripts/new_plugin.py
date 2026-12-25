"""Scaffold a new Clean Architecture Microtool plugin under packages/."""

import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python scripts/new_plugin.py <plugin_name>")
        sys.exit(1)

    raw_name = sys.argv[1].strip().lower().replace("-", "_")
    kebab_name = raw_name.replace("_", "-")
    pkg_dir = Path("packages") / f"microtools-{kebab_name}"
    src_dir = pkg_dir / "src" / f"microtools_{raw_name}"

    if pkg_dir.exists():
        print(f"Error: {pkg_dir} already exists.")
        sys.exit(1)

    for sub in [
        src_dir / "domain",
        src_dir / "application",
        src_dir / "adapters",
        src_dir / "django_app" / "migrations",
        pkg_dir / "tests" / "unit",
        pkg_dir / "tests" / "integration",
    ]:
        sub.mkdir(parents=True, exist_ok=True)
        (sub / "__init__.py").touch()

    (src_dir / "__init__.py").touch()
    (pkg_dir / "pyproject.toml").write_text(
        f"""[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "microtools-{kebab_name}"
version = "0.1.0"
description = "{raw_name.title()} plugin for Microtools."
requires-python = ">=3.11"
dependencies = [
    "microtools-core>=0.1.0",
    "django>=5.0",
]

[tool.hatch.build.targets.wheel]
packages = ["src/microtools_{raw_name}"]
"""
    )
    print(f"Scaffolded {pkg_dir}. Add 'microtools-{kebab_name}' to root pyproject.toml and run 'uv sync'.")


if __name__ == "__main__":
    main()
