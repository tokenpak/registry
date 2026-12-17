# SPDX-License-Identifier: Apache-2.0
"""Deprecated compatibility shim for ``tokenpak_protocol_validator.__main__``."""

from __future__ import annotations

import importlib as _importlib
import sys as _sys
import warnings as _warnings

_warnings.warn(
    "tokenpak_tip_validator.__main__ is deprecated; import from tokenpak_protocol_validator.__main__ instead.",
    DeprecationWarning,
    stacklevel=2,
)

_sys.modules[__name__] = _importlib.import_module("tokenpak_protocol_validator.__main__")
