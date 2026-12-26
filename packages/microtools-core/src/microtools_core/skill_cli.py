import argparse
from importlib import resources
from pathlib import Path


def get_skill_text() -> str:
    return (
        resources.files("microtools_core")
        .joinpath("skills/SKILL.md")
        .read_text(encoding="utf-8")
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="microtools-skill",
        description="Install or print the bundled Microtools AI Agent SKILL.md.",
    )
    parser.add_argument(
        "--install",
        metavar="DIR",
        help="Target directory to write SKILL.md into (e.g. .gemini/skills/microtools).",
    )
    args = parser.parse_args()
    content = get_skill_text()
    if args.install:
        target = Path(args.install) / "SKILL.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        print(f"Installed Microtools skill to {target}")
    else:
        print(content)


if __name__ == "__main__":
    main()
