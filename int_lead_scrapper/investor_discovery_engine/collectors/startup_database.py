from __future__ import annotations

import os
from typing import List, Dict


class StartupDatabaseCollector:
    """
    Optional integration point for public startup DB APIs. Returns [] by default.
    Ensure only public metadata is used when implementing.
    """

    def __init__(self):
        self.api_key = os.getenv('STARTUP_DB_API_KEY', '')

    def collect(self) -> List[Dict]:
        # Implement with a public API if available.
        return []
