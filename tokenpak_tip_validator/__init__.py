# SPDX-License-Identifier: Apache-2.0
"""Deprecated compatibility shim for ``tokenpak_protocol_validator``."""

from __future__ import annotations

import importlib as _importlib
import sys as _sys
import types as _types
import warnings as _warnings
from pathlib import Path as _Path

_warnings.warn(
    "tokenpak_tip_validator is deprecated; import from tokenpak_protocol_validator instead.",
    DeprecationWarning,
    stacklevel=2,
)

_OWN_ATTRS = frozenset({"__name__", "__doc__", "__package__", "__loader__", "__spec__", "__file__", "__path__", "__cached__", "__dict__", "__class__"})


class _Proxy(_types.ModuleType):
    def _target(self):
        return _importlib.import_module("tokenpak_protocol_validator")
    def __getattr__(self, name):
        return getattr(self._target(), name)
    def __setattr__(self, name, value):
        if name in _OWN_ATTRS:
            super().__setattr__(name, value)
            return
        setattr(self._target(), name, value)
    def __dir__(self):
        return sorted(set(super().__dir__()) | set(dir(self._target())))


_cur = _sys.modules[__name__]
_proxy = _Proxy(__name__, __doc__)
_proxy.__file__ = __file__
_proxy.__package__ = __package__
_proxy.__path__ = [str(_Path(__file__).resolve().parent)]
_proxy.__spec__ = getattr(_cur, "__spec__", None)
_proxy.__loader__ = getattr(_cur, "__loader__", None)
_sys.modules[__name__] = _proxy
