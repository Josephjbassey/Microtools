"""Build a unified microtools-core wheel and sdist containing all 12 Microtools modules."""

import shutil
from pathlib import Path
import subprocess
import tempfile


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    dist_dir = root / "dist"
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    dist_dir.mkdir()

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "microtools-core"
        src_stage = stage / "src"
        src_stage.mkdir(parents=True)

        shutil.copy2(root / "packages" / "microtools-core" / "README.md", stage / "README.md")

        wheel_packages: list[str] = []
        for pkg_src in sorted((root / "packages").glob("microtools-*/src/microtools_*")):
            if pkg_src.is_dir():
                shutil.copytree(
                    pkg_src,
                    src_stage / pkg_src.name,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
                )
                wheel_packages.append(f'"src/{pkg_src.name}"')

        toml_text = (root / "packages" / "microtools-core" / "pyproject.toml").read_text(
            encoding="utf-8"
        )
        toml_text = toml_text.replace(
            'packages = ["src/microtools_core"]',
            "packages = [\n    " + ",\n    ".join(wheel_packages) + ",\n]",
        )
        (stage / "pyproject.toml").write_text(toml_text, encoding="utf-8")

        subprocess.run(
            ["uv", "build", str(stage), "--out-dir", str(dist_dir)],
            check=True,
        )


if __name__ == "__main__":
    main()
