# Microtools

**All-in-one, Clean Architecture Django plugin suite.**  
Install **one package** (`pip install microtools-core`) and enable only the modules your project needs—each works **independently** out of the box and **couples automatically** through a shared event bus without cross-app foreign keys or tight coupling.

See the full tabbed module documentation in [packages/microtools-core/README.md](packages/microtools-core/README.md).

## Development & Quality Gates
```bash
uv sync
uv run pytest -v
uv run ruff check packages/
uv run lint-imports
```

## Build Unified Bundle (`microtools-core`)
```bash
uv run python scripts/build_bundle.py
```
