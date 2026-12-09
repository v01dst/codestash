import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from codestash import SnippetStore
from codestash import __main__ as cli


class TestStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "store.json"
        self.store = SnippetStore(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_get_list(self):
        snip = self.store.add("hello", "print('hi')", language="python", tags=["demo"])
        self.assertEqual(self.store.get(snip["id"])["code"], "print('hi')")
        self.assertEqual(self.store.get("HELLO")["name"], "hello")
        self.assertEqual(len(self.store), 1)

    def test_duplicate_name_rejected(self):
        self.store.add("one", "x")
        with self.assertRaises(ValueError):
            self.store.add("ONE", "y")

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            self.store.add("", "x")
        with self.assertRaises(ValueError):
            self.store.add("x", "")

    def test_search_and_tags(self):
        self.store.add("retry", "for attempt in range(3): ...", "python", ["net"])
        self.store.add("sql-q", "SELECT * FROM users", "sql", ["db"])
        self.assertEqual(len(self.store.search("attempt")), 1)
        self.assertEqual(len(self.store.search("DB")), 1)
        self.assertEqual(len(self.store.by_tag("net")), 1)
        self.assertEqual(self.store.search("nothing"), [])

    def test_remove_and_update_tags(self):
        self.store.add("a", "1", tags=["old"])
        self.store.update_tags("a", ["new", "shiny"])
        self.assertEqual(self.store.get("a")["tags"], ["new", "shiny"])
        self.store.remove("a")
        with self.assertRaises(KeyError):
            self.store.get("a")

    def test_persistence_roundtrip(self):
        self.store.add("persist", "data", tags=["t"])
        fresh = SnippetStore(self.path)
        self.assertEqual(fresh.get("persist")["code"], "data")

    def test_cli_add_list_show(self):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["--store", str(self.path), "add", "greet",
                           "--code", "echo hi", "--lang", "bash", "--tags", "cli"])
        self.assertEqual(rc, 0)
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["--store", str(self.path), "list"])
        self.assertEqual(rc, 0)
        self.assertIn("greet", out.getvalue())
        out = io.StringIO()
        with redirect_stdout(out):
            cli.main(["--store", str(self.path), "show", "greet"])
        self.assertIn("echo hi", out.getvalue())

    def test_rename(self):
        self.store.add("old-name", "code")
        self.store.add("taken", "x")
        renamed = self.store.rename("old-name", "new-name")
        self.assertEqual(renamed["name"], "new-name")
        self.assertEqual(self.store.get("new-name")["code"], "code")
        with self.assertRaises(ValueError):
            self.store.rename("new-name", "taken")
        with self.assertRaises(ValueError):
            self.store.rename("new-name", "")

    def test_cli_missing_snippet(self):
        self.assertEqual(cli.main(["--store", str(self.path), "show", "ghost"]), 1)


if __name__ == "__main__":
    unittest.main()
