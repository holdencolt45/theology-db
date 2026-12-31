#!/usr/bin/env python3
"""Re-run integrity checks against theology.db (read-only)."""

from theology_db.verify import main

if __name__ == "__main__":
    raise SystemExit(main())
