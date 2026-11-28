"""Keep the lists of names (credits, colophon) in alphabetical order, by first name as written.

A list of names is a run of bullet lines with a GitHub handle, like

    * Jort Driegen · [@jortdr](https://github.com/jortdr)

Accents do not count (Joël sorts as Joel) and neither does case.

    python tools/sort_names.py          # sort the lists in place
    python tools/sort_names.py --check  # exit 1 if a list is out of order (CI)

Only the Python standard library is needed.
"""
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_LINE = re.compile(r"^\s*[*-]\s+(?P<name>[^·\[\n]+?)\s+[·-]\s+\[@")


def key(line: str) -> str:
    name = NAME_LINE.match(line).group("name")
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return plain.casefold()


def sort_lists(text: str) -> str:
    lines = text.split("\n")
    out, run = [], []
    for line in lines + [""]:
        if NAME_LINE.match(line):
            run.append(line)
            continue
        out.extend(sorted(run, key=key))
        run = []
        out.append(line)
    return "\n".join(out[:-1])


def main() -> None:
    check = "--check" in sys.argv
    unsorted = []
    for path in sorted(ROOT.rglob("*.md")):
        if ".git" in path.parts:
            continue
        raw = path.read_bytes().decode("utf-8")
        newline = "\r\n" if "\r\n" in raw else "\n"
        text = raw.replace("\r\n", "\n")
        wanted = sort_lists(text)
        if wanted != text:
            unsorted.append(path.relative_to(ROOT))
            if not check:
                path.write_bytes(wanted.replace("\n", newline).encode("utf-8"))
    if check and unsorted:
        print("Names out of alphabetical order (run python tools/sort_names.py):", *unsorted, sep="\n  ")
        sys.exit(1)
    print("Sorted:", *unsorted, sep="\n  ") if unsorted else print("All name lists are in alphabetical order")


if __name__ == "__main__":
    main()
