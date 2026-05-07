"""Allow running veridex as ``python -m veridex``."""
from __future__ import annotations

import sys

from .cli import main

sys.exit(main())
