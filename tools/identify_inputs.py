#!/usr/bin/env python3
"""Record private Saturn inputs without copying game bytes into the repository."""
import argparse
import hashlib
import json
from pathlib import Path


def identify(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        while block := f.read(1024 * 1024):
            h.update(block)
    return {'bytes': path.stat().st_size, 'sha256': h.hexdigest()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--title', choices=['f', 'ff'], required=True)
    p.add_argument('--chd', type=Path, required=True)
    p.add_argument('--executable', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    report = {'title': a.title, 'platform': 'Sega Saturn',
              'inputs': {'chd': identify(a.chd), 'executable_0': identify(a.executable)},
              'status': 'Input hashes only; revision and runtime behavior require separate verification.'}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
