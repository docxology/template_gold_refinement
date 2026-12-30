#!/usr/bin/env python3
"""Check or refresh the resolved documentation after an SDK build."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from template_gold_refinement.edition import publish_edition  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        changed = publish_edition(ROOT, write=args.write)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    if changed:
        print("Updated" if args.write else "Stale", ", ".join(changed))
    else:
        print("Standalone edition matches the validated manuscript")
    return int(args.check and bool(changed))


if __name__ == "__main__":
    raise SystemExit(main())
