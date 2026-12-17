# SPDX-License-Identifier: Apache-2.0
"""Deprecated compatibility shim for ``tokenpak_protocol_validator.profiles``."""

from __future__ import annotations

import importlib as _importlib
import sys as _sys
import warnings as _warnings

_warnings.warn(
    "tokenpak_tip_validator.profiles is deprecated; import from tokenpak_protocol_validator.profiles instead.",
    DeprecationWarning,
    stacklevel=2,
)

_sys.modules[__name__] = _importlib.import_module("tokenpak_protocol_validator.profiles")
