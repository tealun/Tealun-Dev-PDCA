#!/usr/bin/env python3
"""Generate self-contained shared references from the suite's canonical files.

Run after changing a canonical reference. Use --check in validation to reject drift.
"""
from __future__ import annotations

import argparse
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = ('planner', 'tasker', 'bugfixer', 'auditor', 'evolver', 'explainer')
SHARED = ('operating-contract.md', 'risk-surfaces.md')


def synchronize(root: Path = REPO, check: bool = False) -> list[str]:
    errors = []
    canonical = root / 'suite' / 'dev-pdca' / 'references'
    for filename in SHARED:
        source = canonical / filename
        if not source.is_file():
            errors.append(f'missing canonical reference: {source.relative_to(root)}')
            continue
        data = source.read_bytes()
        for skill in SKILLS:
            destination = root / skill / 'references' / filename
            if destination.is_file() and destination.read_bytes() == data:
                continue
            if check:
                errors.append(f'shared reference differs or is missing: {destination.relative_to(root)}')
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    errors = synchronize(check=args.check)
    if errors:
        print('\n'.join(errors))
        return 1
    print('ok: shared references match canonical sources' if args.check else 'updated shared references')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
