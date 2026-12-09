"""A tiny snippet vault stored in a single JSON file."""

import json
import os
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_STORE = Path(os.environ.get("CODESTASH_STORE", Path.home() / ".codestash.json"))


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class SnippetStore:
    def __init__(self, path=None):
        self.path = Path(path) if path else DEFAULT_STORE
        self._data = {"snippets": []}
        self.load()

    def load(self):
        if self.path.exists():
            text = self.path.read_text(encoding="utf-8").strip()
            if text:
                data = json.loads(text)
                if not isinstance(data, dict) or not isinstance(data.get("snippets"), list):
                    raise ValueError(f"corrupt snippet store: {self.path}")
                self._data = data
        return self._data

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(dir=str(self.path.parent), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(self._data, fh, indent=2, ensure_ascii=False)
            os.replace(tmp_name, self.path)
        except BaseException:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise

    # -- CRUD -----------------------------------------------------------------

    def add(self, name, code, language="", tags=None):
        name = (name or "").strip()
        if not name:
            raise ValueError("snippet name must not be empty")
        if any(s["name"].lower() == name.lower() for s in self._data["snippets"]):
            raise ValueError(f"a snippet named {name!r} already exists")
        if code is None or str(code) == "":
            raise ValueError("snippet code must not be empty")
        snippet = {
            "id": uuid.uuid4().hex[:12],
            "name": name,
            "language": language or "",
            "tags": list(tags or []),
            "code": str(code),
            "created": _now(),
            "updated": _now(),
        }
        self._data["snippets"].append(snippet)
        self.save()
        return snippet

    def _find_one(self, key):
        key = str(key)
        for s in self._data["snippets"]:
            if s["id"] == key or s["name"].lower() == key.lower():
                return s
        return None

    def get(self, key):
        snippet = self._find_one(key)
        if snippet is None:
            raise KeyError(f"no snippet matching {key!r}")
        return snippet

    def remove(self, key):
        snippet = self.get(key)
        self._data["snippets"].remove(snippet)
        self.save()
        return snippet

    def rename(self, key, new_name):
        snippet = self.get(key)
        new_name = (new_name or "").strip()
        if not new_name:
            raise ValueError("new name must not be empty")
        if any(s["name"].lower() == new_name.lower() and s is not snippet
               for s in self._data["snippets"]):
            raise ValueError(f"a snippet named {new_name!r} already exists")
        snippet["name"] = new_name
        snippet["updated"] = _now()
        self.save()
        return snippet

    def update_tags(self, key, tags):
        snippet = self.get(key)
        snippet["tags"] = list(tags)
        snippet["updated"] = _now()
        self.save()
        return snippet

    # -- Queries ---------------------------------------------------------------

    def all(self):
        return list(self._data["snippets"])

    def search(self, query):
        q = str(query).lower()
        return [s for s in self._data["snippets"]
                if q in s["name"].lower() or q in s["code"].lower()
                or any(q in t.lower() for t in s["tags"])
                or q in s["language"].lower()]

    def by_tag(self, tag):
        t = str(tag).lower()
        return [s for s in self._data["snippets"]
                if any(x.lower() == t for x in s["tags"])]

    def __len__(self):
        return len(self._data["snippets"])
