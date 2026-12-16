"""Serialize complete input assembly against plugin configuration changes."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

from lib.infra.data_root_layout import DataRootLayout
from lib.plugins.registry import PluginRegistry

_active_roots: ContextVar[frozenset[Path]] = ContextVar("plugin_input_roots", default=frozenset())


@contextmanager
def plugin_input_scope(project: Path) -> Generator[None]:
    registry = PluginRegistry(DataRootLayout.for_project_dir(project))
    root = registry.root.resolve()
    active = _active_roots.get()
    if root in active:
        yield
        return
    with registry.lock():
        token = _active_roots.set(active | {root})
        try:
            yield
        finally:
            _active_roots.reset(token)
