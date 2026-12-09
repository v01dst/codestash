# codestash

A tiny snippet vault: stash code snippets (recipes, one-liners, boilerplate) in
one JSON file, then find them again by name, tag or content. Zero dependencies.

```bash
codestash add retry --code "for i in range(3): send()" --lang python --tags net,boot
codestash list
codestash search "attempt"
codestash show retry
codestash copy retry        # to clipboard when a clipboard tool exists
codestash tag retry net,v2
codestash rename retry retry-v2
codestash remove retry
```

Code can also come from a file (`--file retry.py`) or stdin (omit `--code`).

Store location: `~/.codestash.json`, overridable with `--store PATH` or the
`CODESTASH_STORE` environment variable. Writes are atomic (temp file + rename).

## Library

```python
from codestash import SnippetStore

store = SnippetStore("snippets.json")
store.add("hello", "print('hi')", language="python", tags=["demo"])
store.search("hi")          # substring over name, code, tags, language
store.by_tag("demo")
store.get("hello")["code"]
store.remove("hello")
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see `LICENSE`.
