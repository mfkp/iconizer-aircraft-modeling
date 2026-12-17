#!/usr/bin/env python3
"""Run boeing_3views.py render/photos stages on a folder that is not on Boeing's page.

Usage: python3 prep_cad.py <FOLDER> "<photo search>" [render|photos|all] [--force]
Example: python3 prep_cad.py A310 "Airbus A310-300" all
"""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))  # boeing_3views.py sits next to this script
import boeing_3views as b3

folder, query = sys.argv[1], sys.argv[2]
stage = sys.argv[3] if len(sys.argv) > 3 else 'all'
args = SimpleNamespace(only=folder, force='--force' in sys.argv)
entry = {'file': None, 'url': None, 'label': query, 'icao': folder, 'variant': None,
         'folder': folder, 'row': {'name': query}, 'problem': None}
if stage in ('render', 'all'):
    b3.stage_render([entry], args)
if stage in ('photos', 'all'):
    b3.stage_photos([entry], args)
