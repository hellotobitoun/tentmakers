#!/usr/bin/env python3
"""Measure WCAG 2.1 contrast between two colours.

Usage: python3 contrast.py "#1A1A1A" "#F3EEE4"
Accepts #RGB, #RRGGBB, or rgb(r, g, b). Prints the ratio and pass/fail for AA.
Exit code 0 if it passes AA for normal text, 1 if not, 2 on bad input.
"""
import re
import sys


def parse(colour):
    c = colour.strip().lower()
    m = re.fullmatch(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*[\d.]+\s*)?\)", c)
    if m:
        return tuple(int(v) for v in m.groups())
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    if not re.fullmatch(r"[0-9a-f]{6}", c):
        raise ValueError(f"not a colour: {colour}")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def luminance(rgb):
    def channel(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    if len(sys.argv) != 3:
        print(__doc__.strip())
        return 2
    try:
        fg, bg = parse(sys.argv[1]), parse(sys.argv[2])
    except ValueError as e:
        print(e)
        return 2
    r = ratio(fg, bg)
    normal = r >= 4.5
    large = r >= 3.0
    print(f"{sys.argv[1]} on {sys.argv[2]}: {r:.2f}:1")
    print(f"  normal text (AA 4.5:1): {'pass' if normal else 'FAIL'}")
    print(f"  large text  (AA 3:1):   {'pass' if large else 'FAIL'}")
    return 0 if normal else 1


if __name__ == "__main__":
    sys.exit(main())
