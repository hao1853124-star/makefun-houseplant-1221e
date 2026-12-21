"""Publish the houseplant line after checking the bounty gate.

The resigned plant speaks from entry.txt beside this file. This runner
accepts only one clean line of at most 160 characters, copies it into
the output folder exactly as written, and reads the copy back to prove
nothing changed on the way out.
"""

import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_FILE = HERE / "entry.txt"
OUTPUT_FOLDER = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUTPUT_FILE = OUTPUT_FOLDER / "entry.txt"
CHARACTER_LIMIT = 160
SENTENCE_ENDINGS = (".", "!", "?")


def load_line():
    raw = SOURCE_FILE.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("entry.txt starts with a byte order mark")
    if raw.endswith((b"\n", b"\r")):
        raise SystemExit("entry.txt ends with a newline")
    if b"\t" in raw:
        raise SystemExit("entry.txt contains a tab character")
    return raw.decode("utf-8")


def gate_problems(line):
    found = []
    if "\n" in line or "\r" in line:
        found.append("the entry spans more than one line")
    if line != line.strip() or not line.strip():
        found.append("the entry has stray outer whitespace")
    if "  " in line:
        found.append("the entry contains a double space")
    if not line.endswith(SENTENCE_ENDINGS):
        found.append("the entry lacks closing punctuation")
    if any(mark in ".!?" for mark in line[:-1]):
        found.append("the entry is not a single sentence")
    if len(line) > CHARACTER_LIMIT:
        found.append(f"the entry is {len(line)} chars, over {CHARACTER_LIMIT}")
    words = line.split()
    if len(words) < 5:
        found.append("the entry has fewer than five words")
    if any(a == b == c for a, b, c in zip(words, words[1:], words[2:])):
        found.append("the entry repeats one word three times running")
    return found


def publish(line):
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(line, encoding="utf-8")
    if OUTPUT_FILE.read_bytes() != SOURCE_FILE.read_bytes():
        raise SystemExit("the published copy differs from entry.txt")
    return OUTPUT_FILE


def main():
    line = load_line()
    problems = gate_problems(line)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    destination = publish(line)
    print(f"houseplant line accepted: {len(line)} characters -> {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
