"""Locate an external OneTake installation without running or copying it."""
import argparse
import os
from pathlib import Path


def resolve(home, *, noncommercial=False):
    if not home:
        raise ValueError("Set ONETAKE_HOME or pass --home with the folder containing OneTake's SKILL.md.")
    root = Path(home).expanduser().resolve()
    entry = root / "SKILL.md"
    if entry.resolve() == Path(__file__).resolve().parents[1] / "SKILL.md":
        raise ValueError("Choose the separate OneTake installation, not the BTS integration.")
    for relative in ("SKILL.md", "lib/motion.js", "scripts/render.py", "scripts/verify_promo.py"):
        if not (root / relative).is_file():
            raise ValueError(f"Missing {relative} in {root}. Choose the OneTake installation folder.")

    # A configured folder is not proof of a commercial licence. Catch the known public edition.
    if not noncommercial:
        header = entry.read_text(encoding="utf-8-sig").partition("\n---\n")[0]
        licence = root / "LICENSE"
        terms = licence.read_text(encoding="utf-8-sig") if licence.is_file() else ""
        if (any(line.lower().startswith("license: polyform noncommercial") for line in header.splitlines())
                or any(line.lstrip("# ").lower().startswith("polyform noncommercial license")
                       for line in terms.splitlines())):
            raise ValueError("The public OneTake edition is noncommercial. For BTS or client work, "
                             "point ONETAKE_HOME at the licensed Pro folder. Use --noncommercial "
                             "only for noncommercial projects.")
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", default=os.environ.get("ONETAKE_HOME"), help="OneTake installation folder")
    parser.add_argument("--noncommercial", action="store_true", help="Allow the public edition for noncommercial use")
    args = parser.parse_args()
    try:
        print(resolve(args.home, noncommercial=args.noncommercial))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
