"""codestash — a tiny snippet vault (JSON-backed) with a CLI."""

from .store import SnippetStore, DEFAULT_STORE

__version__ = "0.1.0"

__all__ = ["SnippetStore", "DEFAULT_STORE", "__version__"]
