#!/usr/bin/env python3
"""Audit CSS for consistency and motion problems.

Usage: python3 css-audit.py FILE [FILE ...]
Reads .css files, or the <style> blocks of .html files. Rules inside :root
(and [data-theme] or .theme-* blocks at the top level) count as the token block.

Flags (each with file and line):
  raw font-size      a font-size that is not var(--...), inherit or a percentage/em
  off-grid space     a margin, padding or gap in px that is not a multiple of 4
  raw colour         a hex, rgb(), hsl() or oklch() value outside the token block
  raw duration       a transition or animation time typed by hand, not var(--...)
  raw curve          a cubic-bezier() or ease keyword typed by hand in a transition or animation
  off-scale space    a px margin, padding or gap not on the spacing scale (default
                     0 4 8 12 16 24 32 48 64 96; change with --scale 0,4,8,...)
  transition all     `transition: all` or `transition-property: all`
  layout animated    a transition on a property other than transform, opacity,
                     colour, background, border-color, outline, box-shadow or filter
  endless animation  an animation set to run forever (infinite)
  hover on touch     a :hover rule not inside @media (hover: hover)
  no reduced motion  the files animate but never mention prefers-reduced-motion
Counts (listed, not flagged): distinct border-radius and box-shadow values.
Not checked: named colours (white, red), rem or em spacing, rules inside @keyframes,
and native CSS nesting. Look for those by eye.

Exit code 1 if anything was flagged. Each flag is fixed or kept with a written reason.
"""
import re
import sys
from collections import Counter

SPACE_PROPS = re.compile(r"^(margin|padding|gap|row-gap|column-gap)(-(top|right|bottom|left|block|inline)(-(start|end))?)?$")
COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(rgba?|hsla?|oklch|oklab|lab|lch)\(")
CHEAP = {"grid-template-rows", "grid-template-columns", "transform", "opacity", "color", "background-color", "background", "border-color",
         "outline", "outline-color", "box-shadow", "filter", "fill", "stroke", "translate", "scale", "rotate"}
TIME = re.compile(r"(?<![\w-])\d*\.?\d+m?s\b")
CURVE = re.compile(r"cubic-bezier\(|(?<![\w-])(ease|ease-in|ease-out|ease-in-out)(?![\w-])")
SCALE = {0, 4, 8, 12, 16, 24, 32, 48, 64, 96}


def split_top(value):
    """Split on commas that are not inside brackets."""
    out, depth, cur = [], 0, ""
    for ch in value:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur); cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def drop_vars(value):
    """Remove var(...) calls, including nested brackets inside a fallback."""
    out, i = "", 0
    while i < len(value):
        if value.startswith("var(", i):
            depth, j = 0, i
            while j < len(value):
                if value[j] == "(":
                    depth += 1
                elif value[j] == ")":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            i = j + 1
        else:
            out += value[i]; i += 1
    return out


def strip_comments(text):
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)


def css_sources(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    if path.lower().endswith((".html", ".htm")):
        out = []
        for m in re.finditer(r"(<style\b[^>]*>)(.*?)</style>", text, flags=re.S | re.I):
            start_line = text.count("\n", 0, m.start(2)) + 1
            out.append((start_line, m.group(2)))
        return out
    return [(1, text)]


def walk(css, first_line):
    """Yield (line, context_stack, selector, declarations_text, decl_line) for each rule."""
    css = strip_comments(css)
    stack = []  # list of prelude strings
    i = 0
    buf_start = 0
    n = len(css)
    while i < n:
        ch = css[i]
        if ch == "{":
            prelude = css[buf_start:i].strip()
            line = first_line + css.count("\n", 0, buf_start + (len(css[buf_start:i]) - len(css[buf_start:i].lstrip())))
            if prelude.startswith("@") and not prelude.startswith(("@font-face", "@page")):
                stack.append((prelude, line))
                buf_start = i + 1
            else:
                # a rule: find its closing brace (no nesting assumed inside declarations)
                depth = 1
                j = i + 1
                while j < n and depth:
                    if css[j] == "{":
                        depth += 1
                    elif css[j] == "}":
                        depth -= 1
                    j += 1
                body = css[i + 1:j - 1]
                body_line = first_line + css.count("\n", 0, i + 1)
                yield line, [p for p, _ in stack], prelude, body, body_line
                i = j
                buf_start = i
                continue
        elif ch == "}":
            if stack:
                stack.pop()
            buf_start = i + 1
        i += 1


def declarations(body, body_line):
    pos = 0
    for part in body.split(";"):
        line = body_line + body.count("\n", 0, pos) + (len(part) - len(part.lstrip("\n")) and part[:len(part) - len(part.lstrip())].count("\n"))
        pos += len(part) + 1
        if ":" not in part:
            continue
        prop, _, value = part.partition(":")
        prop = prop.strip().lower()
        value = value.strip()
        if prop:
            yield line, prop, value


def is_token_block(stack, selector):
    sel = selector.strip()
    return (sel == ":root" or sel.startswith(":root") or sel.startswith("[data-theme") or sel.startswith(".theme-")
            or sel in ("html", ":root, html") or sel.startswith(":root,"))


def audit(paths):
    flags = []
    radii, shadows = Counter(), Counter()
    animates = False
    reduced = False
    for path in paths:
        try:
            sources = css_sources(path)
        except OSError as e:
            print(f"{path}: cannot read ({e})")
            sys.exit(2)
        for first_line, css in sources:
            if "prefers-reduced-motion" in css:
                reduced = True
            if "@keyframes" in css:
                animates = True
            for line, stack, selector, body, body_line in walk(css, first_line):
                if selector.lower().startswith(("from", "to")) or re.fullmatch(r"[\d.%,\s]+", selector):
                    continue  # keyframe steps
                token = is_token_block(stack, selector)
                in_hover_query = any(re.search(r"\(\s*hover\s*:\s*hover\s*\)", p) for p in stack if p.startswith("@media"))
                if ":hover" in selector and not in_hover_query:
                    flags.append((path, line, "hover on touch", selector[:80]))
                for dline, prop, value in declarations(body, body_line):
                    low = value.lower()
                    if prop.startswith("--"):
                        if not token and COLOUR.search(drop_vars(value)):
                            flags.append((path, dline, "raw colour", f"{prop}: {value} (a colour token set outside the token block)"))
                        continue
                    if prop == "font" and not token and re.search(r"\d(px|rem)\b", drop_vars(low)):
                        flags.append((path, dline, "raw font-size", f"{prop}: {value}"))
                    if prop == "font-size" and not token:
                        if not re.fullmatch(r"(var\(--[\w-]+\)|inherit|initial|unset|[\d.]+(%|em)|(clamp|min|max|calc)\(.*var\(--.*\))", low):
                            flags.append((path, dline, "raw font-size", f"{prop}: {value}"))
                    if SPACE_PROPS.match(prop) and not token:
                        for px in re.findall(r"(?<![\w.-])(-?\d*\.?\d+)px", drop_vars(low)):
                            v = abs(float(px))
                            if v % 4:
                                flags.append((path, dline, "off-grid space", f"{prop}: {value}"))
                                break
                            if v not in SCALE:
                                flags.append((path, dline, "off-scale space", f"{prop}: {value}"))
                                break
                    if not token:
                        stripped = re.sub(r"url\([^)]*\)", "", value)
                        stripped = re.sub(r"\b(rgba?|hsla?|oklch|oklab|lab|lch)\([^)]*var\(--[^)]*\)[^)]*\)", "", stripped)
                        if COLOUR.search(drop_vars(stripped)):
                            flags.append((path, dline, "raw colour", f"{prop}: {value}"))
                    if prop == "border-radius" or prop.endswith("-radius"):
                        radii[value] += 1
                    if prop == "box-shadow" and low not in ("none", "inherit"):
                        shadows[value] += 1
                    if prop in ("transition", "transition-duration", "animation", "animation-duration"):
                        animates = True
                        no_vars = drop_vars(low)
                        if TIME.search(no_vars) and not re.fullmatch(r"\s*(none|0m?s)\s*", no_vars):
                            flags.append((path, dline, "raw duration", f"{prop}: {value}"))
                        if CURVE.search(no_vars):
                            flags.append((path, dline, "raw curve", f"{prop}: {value}"))
                    if prop in ("transition", "transition-property"):
                        for item in split_top(drop_vars(low)):
                            word = item.strip().split(" ")[0] if item.strip() else ""
                            if word == "all":
                                flags.append((path, dline, "transition all", f"{prop}: {value}"))
                            elif word and word not in CHEAP and not word.startswith("var(") and word not in ("none",) and not TIME.fullmatch(word):
                                flags.append((path, dline, "layout animated", f"{word} (in {prop}: {value})"))
                    if prop in ("animation", "animation-iteration-count") and "infinite" in low:
                        flags.append((path, dline, "endless animation", f"{prop}: {value}"))
    if animates and not reduced:
        flags.append((paths[0], 1, "no reduced motion", "files animate but never mention prefers-reduced-motion"))
    return flags, radii, shadows


def main():
    global SCALE
    args = sys.argv[1:]
    if "--scale" in args:
        i = args.index("--scale")
        try:
            SCALE = {float(v) for v in args[i + 1].split(",")}
        except (IndexError, ValueError):
            print("--scale needs a list like 0,4,8,12,16")
            return 2
        del args[i:i + 2]
    if not args:
        print(__doc__.strip())
        return 2
    flags, radii, shadows = audit(args)
    for path, line, kind, text in flags:
        print(f"{path}:{line}: {kind}: {text.strip()}")
    print(f"distinct border-radius values: {len(radii)} {dict(radii) if radii else ''}")
    print(f"distinct box-shadow values: {len(shadows)}")
    for s, c in shadows.items():
        print(f"  {c}x {s}")
    print(f"{len(flags)} flag(s)")
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
