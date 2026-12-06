#!/usr/bin/env python3
"""Scan copy and pages for the things the gates fail on.

Usage: python3 scan.py FILE [FILE ...]
Reads HTML, Markdown or plain text. Prints one line per flag as
FILE:LINE: KIND: text, then a count. Exit code 1 if anything was flagged.
A flag is fixed, or kept with a one-line written reason. This is a floor, not taste.
"""
import html
import re
import sys

EM_DASH = "\u2014"

PLACEHOLDER_TEXT = [
    r"lorem ipsum", r"dolor sit amet", r"\bTODO\b", r"\bTBD\b", r"your (text|headline|tagline) here",
    r"placeholder", r"sample text", r"xxx+",
]
OPEN_PLACEHOLDERS = [r"\[ADD\b", r"\[PROOF NEEDED"]
PLACEHOLDER_IMAGES = [
    r"placehold", r"via\.placeholder", r"picsum\.photos", r"unsplash\.it", r"dummyimage", r"placekitten",
    r"fakeimg", r"loremflickr",
]
HYPE = [
    "revolutionary", "revolutionize", "game-changer", "game changer", "groundbreaking", "cutting-edge",
    "next-level", "world-class", "best-in-class", "unlock", "unleash", "supercharge", "skyrocket",
    "seamless", "seamlessly", "effortless", "effortlessly", "elevate your", "empower", "synergy",
    "leverage", "disrupt", "magic", "magical", "stunning", "breathtaking", "insane", "mind-blowing",
    "act now", "limited time", "don't miss out", "dont miss out", "last chance", "hurry", "only a few left",
    "before it's too late", "in today's fast-paced", "look no further", "take it to the next level",
]
BAIT = [
    "comment below", "tag a friend", "tag someone", "smash that", "like and share", "drop a comment",
    "comment yes", "who else", "agree?", "thoughts?",
]


def visible_lines(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    if path.lower().endswith((".html", ".htm")):
        # keep line numbers: blank out tags but leave newlines
        text = re.sub(r"<(script|style)\b.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S | re.I)
        raw = text
        text = re.sub(r"<[^>]+>", lambda m: "\n" * m.group(0).count("\n") or " ", text)
        text = html.unescape(text)
        return text.split("\n"), raw.split("\n")
    lines = text.split("\n")
    return lines, lines


def check(path):
    flags = []
    lines, raw = visible_lines(path)
    for i, line in enumerate(lines, 1):
        low = line.lower()
        if EM_DASH in line:
            flags.append((i, "em dash", line))
        for p in OPEN_PLACEHOLDERS:
            if re.search(p, line, re.I):
                flags.append((i, "open placeholder (keep it and list it in the report)", line))
                break
        else:
            for p in PLACEHOLDER_TEXT:
                if re.search(p, line, re.I):
                    flags.append((i, "placeholder text", line))
                    break
        for w in HYPE:
            if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low):
                flags.append((i, f"hype or urgency ({w})", line))
        for w in BAIT:
            if w in low:
                flags.append((i, f"engagement bait ({w})", line))
    for i, line in enumerate(raw, 1):
        for p in PLACEHOLDER_IMAGES:
            if re.search(p, line, re.I):
                flags.append((i, "placeholder image", line))
                break
        for m in re.finditer(r"<button\b[^>]*>(.*?)</button>", line, re.I):
            words = re.sub(r"<[^>]+>", " ", m.group(1)).split()
            if len(words) > 3:
                flags.append((i, f"button over 3 words ({len(words)})", line))
        for m in re.finditer(r"<h[1-3]\b[^>]*>(.*?)</h[1-3]>", line, re.I):
            words = re.sub(r"<[^>]+>", " ", m.group(1)).split()
            if len(words) > 8:
                flags.append((i, f"heading over 8 words ({len(words)})", line))
    return flags


def main():
    if len(sys.argv) < 2:
        print(__doc__.strip())
        return 2
    total = 0
    for path in sys.argv[1:]:
        try:
            flags = check(path)
        except OSError as e:
            print(f"{path}: cannot read ({e})")
            return 2
        for line_no, kind, text in flags:
            print(f"{path}:{line_no}: {kind}: {text.strip()[:120]}")
        total += len(flags)
    print(f"{total} flag(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
