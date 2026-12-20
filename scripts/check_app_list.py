#!/usr/bin/env python3
"""The official kit list mirrors the app's supported games.

catalog/games.tsv must name exactly the title IDs of the app's release list (igawa6/peanuts-native, release/games.json on main,
or peanuts/games.json before the 2026-12-17 layout reaches main). The app list is the source of truth; this list follows it.

    python3 scripts/check_app_list.py    # exit 1 and print the differences when the two lists disagree
"""
import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = 'https://raw.githubusercontent.com/igawa6/peanuts-native/main/'
SOURCES = [APP + 'release/games.json', APP + 'peanuts/games.json']


def app_ids():
    for url in SOURCES:
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                games = json.load(r).get('games') or []
        except Exception:
            continue
        if games:
            return {g['title_id'].upper() for g in games}, url
    sys.exit('check_app_list: the app game list could not be read from ' + ' or '.join(SOURCES))


def kit_ids():
    rows = ROOT.joinpath('catalog', 'games.tsv').read_text(encoding='utf-8').splitlines()
    return {line.split('\t', 1)[0].strip().upper() for line in rows if line.strip() and not line.startswith('#')}


def main():
    app, url = app_ids()
    kits = kit_ids()
    extra, missing = sorted(kits - app), sorted(app - kits)
    for tid in extra:
        print(f'{tid}: in catalog/games.tsv but not in the app list ({url})')
    for tid in missing:
        print(f'{tid}: in the app list ({url}) but not in catalog/games.tsv')
    if extra or missing:
        return 1
    print(f'catalog/games.tsv matches the app list: {len(kits)} games')
    return 0


if __name__ == '__main__':
    sys.exit(main())
