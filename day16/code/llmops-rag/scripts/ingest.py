"""Ingest documents into Qdrant (Day 10).

Usage:  python scripts/ingest.py [path/to/docs]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag import RagService  # noqa: E402
from app.settings import get_settings, load_app_config  # noqa: E402


def main() -> None:
    settings = get_settings()
    service = RagService(settings, load_app_config(settings.app_config_path))
    directory = sys.argv[1] if len(sys.argv) > 1 else None
    print(json.dumps(service.ingest_directory(directory), indent=2))


if __name__ == "__main__":
    main()
