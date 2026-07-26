#!/usr/bin/env bash
set -euo pipefail
python -m ops_context smoke --data data/documents.json --out evidence/generated
