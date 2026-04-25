# SPDX-License-Identifier: Apache-2.0
"""KOSMOS plugin package: seoul_subway.

NOTE: `TOOL` is intentionally NOT re-exported here. It is built
lazily at access time (PEP 562) by `adapter.py` so the scaffold's
tests can run without `kosmos` installed.
"""

from .adapter import adapter
from .schema import LookupInput, LookupOutput

__all__ = ["adapter", "LookupInput", "LookupOutput"]
