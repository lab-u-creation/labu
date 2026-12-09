#!/usr/bin/env python3
"""Rebuild Ver1.1 locally from source, keeping the supplied static assets."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from configure_publication import configure, valid_origin, DEFAULT_ORIGIN

PACKAGE = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--origin', type=valid_origin, default=DEFAULT_ORIGIN)
    parser.add_argument('--mode', choices=('production', 'staging'), default='production')
    parser.add_argument('--output', type=Path, default=PACKAGE / 'public_html')
    parser.add_argument('--refresh-fonts', action='store_true', help='Requires locally installed Noto Sans CJK JP TTC fonts.')
    args = parser.parse_args()
    output = args.output.resolve()
    # Keep developer source and website output separate. Never accept a source parent.
    if output in (PACKAGE, PACKAGE / 'source', PACKAGE / 'tools') or output in PACKAGE.parents:
        parser.error('Choose a dedicated output directory, such as public_html.')
    if not (PACKAGE / 'public_html/assets').is_dir():
        parser.error('Keep the supplied public_html/assets next to this package.')
    with tempfile.TemporaryDirectory(prefix='labu-v1-build-') as temp:
        root = Path(temp)
        shutil.copytree(PACKAGE / 'source', root, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        shutil.copytree(PACKAGE / 'public_html/assets', root / 'dist/assets')
        environment = dict(os.environ, LABU_SITE_ORIGIN=args.origin)
        subprocess.run([sys.executable, str(root / 'scripts/build.py')], cwd=root, env=environment, check=True)
        if args.refresh_fonts:
            subprocess.run([sys.executable, str(root / 'scripts/build_fonts.py')], cwd=root, check=True)
        report = configure(root / 'dist', args.origin, args.mode)
        # Existing files belonging to this artifact are replaced only after a successful build.
        # Do not run this against a live server or a WordPress installation.
        output.mkdir(parents=True, exist_ok=True)
        shutil.copytree(root / 'dist', output, dirs_exist_ok=True)
        shutil.copy2(root / 'content/page-manifest.json', PACKAGE / 'source/content/page-manifest.json')
        print(json.dumps({'output': str(output), **report}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
