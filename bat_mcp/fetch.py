"""Download the input files of the real analyses from the BMD project's public repository.

The files belong to the project (EUPL 1.2), so they are fetched and not copied into this repository.
"""

from pathlib import Path
from urllib.request import urlopen

# One fixed version, so the demo behaves the same tomorrow.
COMMIT = "067c7d05ef6c4a303f665de97ad008c90039ca7e"
BASE = f"https://raw.githubusercontent.com/Biodiversity-Meets-Data/bat-nicegui/{COMMIT}/app/templates"
ANALYSES = (
    "freshwater-sdm",
    "terrestrial-camtrap",
    "terrestrial-captain",
    "terrestrial-ctocc",
    "terrestrial-n2k",
    "terrestrial-sdm",
)
DATA = Path(__file__).resolve().parent.parent / "data"


def main() -> None:
    for name in ANALYSES:
        target = DATA / name / "ro-crate-metadata.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(f"{BASE}/{name}/ro-crate-metadata.json", timeout=30) as reply:
            target.write_bytes(reply.read())
        print("fetched", name)


if __name__ == "__main__":
    main()
