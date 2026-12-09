"""CLI: python -m codestash [--store PATH] add|list|search|show|remove|copy|tag"""

import argparse
import shutil
import subprocess
import sys

from .store import SnippetStore


def _copy_to_clipboard(text):
    for cmd in (["pbcopy"], ["wl-copy"], ["xclip", "-selection", "clipboard"], ["clip.exe"]):
        exe = shutil.which(cmd[0])
        if exe:
            subprocess.run([exe, *cmd[1:]], input=text.encode("utf-8"), check=True)
            return True
    return False


def _show(snippet):
    print(f"{snippet['name']}  [{snippet['id']}]  lang={snippet['language'] or '-'}  "
          f"tags={','.join(snippet['tags']) or '-'}")
    print(snippet["code"])


def _listing(snippets, empty_msg):
    if not snippets:
        print(empty_msg)
        return
    for s in snippets:
        tags = ",".join(s["tags"]) if s["tags"] else "-"
        print(f"{s['id']}  {s['name']}  ({s['language'] or 'text'})  tags: {tags}")


def build_parser():
    p = argparse.ArgumentParser(prog="codestash", description=__doc__)
    p.add_argument("--store", default=None, help="path to the JSON store (default: ~/.codestash.json)")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("add", help="add a snippet")
    a.add_argument("name")
    a.add_argument("--code", default=None, help="snippet code (or use --file / stdin '-code')")
    a.add_argument("--file", default=None, help="read code from a file")
    a.add_argument("--lang", default="")
    a.add_argument("--tags", default="", help="comma-separated tags")

    l = sub.add_parser("list", help="list snippets")
    l.add_argument("--tag", default=None)

    s = sub.add_parser("search", help="search name/code/tags/language")
    s.add_argument("query")

    sh = sub.add_parser("show", help="show one snippet by id or name")
    sh.add_argument("key")

    r = sub.add_parser("remove", help="remove a snippet")
    r.add_argument("key")

    rn = sub.add_parser("rename", help="rename a snippet")
    rn.add_argument("key")
    rn.add_argument("new_name")

    c = sub.add_parser("copy", help="copy a snippet's code to the clipboard")
    c.add_argument("key")

    t = sub.add_parser("tag", help="replace a snippet's tags")
    t.add_argument("key")
    t.add_argument("tags", help="comma-separated tags (empty clears)")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    store = SnippetStore(args.store)
    try:
        if args.command == "add":
            if args.file:
                code = open(args.file, encoding="utf-8").read()
            elif args.code is not None:
                code = args.code
            else:
                code = sys.stdin.read()
            tags = [t.strip() for t in args.tags.split(",") if t.strip()]
            snip = store.add(args.name, code, language=args.lang, tags=tags)
            print(f"added {snip['name']!r} [{snip['id']}]")
        elif args.command == "list":
            snippets = store.by_tag(args.tag) if args.tag else store.all()
            _listing(snippets, "no snippets stashed yet")
        elif args.command == "search":
            _listing(store.search(args.query), "no matches")
        elif args.command == "show":
            _show(store.get(args.key))
        elif args.command == "remove":
            removed = store.remove(args.key)
            print(f"removed {removed['name']!r}")
        elif args.command == "rename":
            snip = store.rename(args.key, args.new_name)
            print(f"renamed to {snip['name']!r}")
        elif args.command == "copy":
            snip = store.get(args.key)
            if _copy_to_clipboard(snip["code"]):
                print(f"copied {snip['name']!r} to clipboard")
            else:
                print(snip["code"])
                print("(no clipboard tool found — printed above)", file=sys.stderr)
        elif args.command == "tag":
            tags = [t.strip() for t in args.tags.split(",") if t.strip()]
            snip = store.update_tags(args.key, tags)
            print(f"{snip['name']!r} tags: {','.join(tags) or '-'}")
    except (ValueError, KeyError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
