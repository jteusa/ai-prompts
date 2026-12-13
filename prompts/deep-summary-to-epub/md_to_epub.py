#!/usr/bin/env python3
"""
md_to_epub.py - Convert a Markdown (including Obsidian-style) note into a valid EPUB 3.

Usage:
    python md_to_epub.py INPUT.md [-o OUTPUT.epub] [--title T] [--author A] [--lang en]

Requires Python-Markdown only (`pip install markdown`); everything else is stdlib.
Recommended throwaway setup:
    python3 -m venv /tmp/md2epub-venv && /tmp/md2epub-venv/bin/pip install -q markdown
    /tmp/md2epub-venv/bin/python md_to_epub.py summary.md

What it does:
  * strips YAML frontmatter (and uses its title/author/lang/description as metadata)
  * turns [[wiki-links]] into italics, Obsidian callouts into bold-titled blockquotes
  * inserts the blank lines Python-Markdown needs before lists/tables
  * rescales 2-space nested lists to the 4-space indentation Python-Markdown needs
  * converts to XHTML, splits into one chapter file per H2, builds nav.xhtml + toc.ncx
  * writes the EPUB (mimetype first, stored uncompressed) and self-checks the result

Exit code is 0 when every check passes, 1 otherwise (the EPUB is still written).
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import shutil
import subprocess
import sys
import uuid
import zipfile
import xml.etree.ElementTree as ET
from html.entities import name2codepoint
from pathlib import Path

try:
    import markdown
except ImportError:
    sys.exit(
        "Python-Markdown is not installed. Set up a throwaway venv:\n"
        "  python3 -m venv /tmp/md2epub-venv && /tmp/md2epub-venv/bin/pip install -q markdown\n"
        "then run:  /tmp/md2epub-venv/bin/python md_to_epub.py INPUT.md"
    )

# --------------------------------------------------------------------------- #
# 1. Markdown cleanup
# --------------------------------------------------------------------------- #

FRONTMATTER = re.compile(r"\A﻿?---[ \t]*\n(.*?)\n(?:---|\.\.\.)[ \t]*(?:\n|\Z)", re.S)
FENCE = re.compile(r"^\s*(```|~~~)")
WIKILINK = re.compile(r"!?\[\[([^\]|#]*)(?:#([^\]|]*))?(?:\|([^\]]*))?\]\]")
CALLOUT = re.compile(r"^(>\s*)\[!(\w+)\][-+]?[ \t]*(.*)$")
HIGHLIGHT = re.compile(r"==([^=\n]+?)==")
LIST_ITEM = re.compile(r"^( *)([-*+]|\d+[.)])\s")
BLOCK_START = re.compile(r"^([-*+]\s|\d+[.)]\s|\|)")
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")


def split_frontmatter(text: str) -> tuple[dict, str]:
    m = FRONTMATTER.match(text)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
        if not km:
            continue
        val = km.group(2).strip()
        if val.startswith("[") and val.endswith("]"):
            val = ", ".join(v.strip().strip("\"'") for v in val[1:-1].split(",") if v.strip())
        meta[km.group(1).lower()] = val.strip("\"'")
    return meta, text[m.end():]


KNOWN_TAGS = set(
    "a abbr b blockquote br caption cite code col colgroup dd del details div dl dt em figcaption "
    "figure h1 h2 h3 h4 h5 h6 hr i img ins kbd li mark ol p pre q s samp small span strong sub "
    "summary sup table tbody td tfoot th thead tr u ul var".split()
)
ANGLE = re.compile(r"<(/?)([^\s<>/!][^<>]*?)>")
INLINE_CODE = re.compile(r"(`+)(.+?)\1")


def escape_unknown_tags(line: str) -> str:
    """Escape <placeholder>-style text that Python-Markdown would pass through as raw HTML."""
    def fix(seg: str) -> str:
        def rep(m: re.Match) -> str:
            name = re.match(r"[A-Za-z][\w-]*", m.group(2))
            if name and name.group(0).lower() in KNOWN_TAGS and (
                not m.group(1) or m.group(2) == name.group(0)
            ):
                return m.group(0)
            if re.match(r"(https?|mailto):", m.group(2)):
                return m.group(0)  # <https://autolink>
            return "&lt;" + m.group(0)[1:]
        return ANGLE.sub(rep, seg)

    parts, last = [], 0
    for m in INLINE_CODE.finditer(line):
        parts.append(fix(line[last:m.start()]))
        parts.append(m.group(0))
        last = m.end()
    parts.append(fix(line[last:]))
    return "".join(parts)


def _wiki(m: re.Match) -> str:
    label = (m.group(3) or m.group(1) or m.group(2) or "").strip()
    return f"*{label}*" if label else ""


def clean_lines(lines: list[str]) -> list[str]:
    """Wiki-links, callouts, highlights - outside fenced code only."""
    out, in_code = [], False
    for line in lines:
        if FENCE.match(line):
            in_code = not in_code
            out.append(line)
            continue
        if in_code:
            out.append(line)
            continue
        line = escape_unknown_tags(WIKILINK.sub(_wiki, line))
        line = HIGHLIGHT.sub(r"<mark>\1</mark>", line)
        cm = CALLOUT.match(line)
        if cm:
            title = cm.group(3).strip() or cm.group(2).capitalize()
            out.extend([f"{cm.group(1)}**{title}**", ">"])
            continue
        out.append(line)
    return out


def normalize_list_indent(lines: list[str]) -> list[str]:
    """Python-Markdown needs 4 spaces per nesting level; Obsidian/LLMs often use 2."""
    indents, in_code = [], False
    for line in lines:
        if FENCE.match(line):
            in_code = not in_code
        elif not in_code:
            m = LIST_ITEM.match(line)
            if m and m.group(1):
                indents.append(len(m.group(1)))
    if not indents or min(indents) >= 4:
        return lines
    unit = min(indents)
    out, in_list, in_code = [], False, False
    for line in lines:
        if FENCE.match(line) and not line.startswith(" "):
            in_code = not in_code
        if in_code:
            out.append(line)
            continue
        if not line.strip():
            out.append(line)
            continue
        lead = len(line) - len(line.lstrip(" "))
        if lead == 0:
            in_list = bool(LIST_ITEM.match(line))
            out.append(line)
        elif in_list:
            out.append(" " * (max(1, lead // unit) * 4) + line.lstrip(" "))
        else:
            out.append(line)
    return out


def add_blank_lines(lines: list[str]) -> list[str]:
    """Insert the blank lines Python-Markdown needs.

    * before a list/table that directly follows regular text
    * before a fenced code block that directly follows text
    * between a bulleted and a numbered list that touch (type switch)
    * after a table that has regular text glued to its last row

    Note: a bold line such as '**Four attributes:**' is *regular text* here - the
    regex requires '- ', '* ', '+ ', '1. ' or '|', so '**' never counts as a list.
    """
    out: list[str] = []
    in_code = False
    top_list_type = None  # "ul" / "ol" of the current top-level list, if any
    for line in lines:
        prev = out[-1] if out else ""
        if FENCE.match(line):
            if not in_code and prev.strip():
                out.append("")
            in_code = not in_code
            out.append(line)
            continue
        if in_code:
            out.append(line)
            continue
        if not line.strip():
            top_list_type = None
            out.append(line)
            continue

        indented = line.startswith((" ", "\t"))
        is_block = bool(BLOCK_START.match(line))
        prev_is_text = bool(
            prev.strip() and not BLOCK_START.match(prev) and not prev.startswith((" ", "\t"))
        )
        li = LIST_ITEM.match(line)
        cur_type = None
        if li and not li.group(1):
            cur_type = "ol" if li.group(2)[0].isdigit() else "ul"

        if is_block and prev_is_text:
            out.append("")
        elif cur_type and top_list_type and cur_type != top_list_type:
            out.append("")
        elif not is_block and not indented and prev.startswith("|"):
            out.append("")  # text glued to the bottom of a table

        if cur_type:
            top_list_type = cur_type
        elif not indented:
            top_list_type = None
        out.append(line)
    return out


def clean_title(raw: str) -> str:
    t = re.sub(r"[*_`]", "", raw).strip()
    t = re.sub(r"^\d{4}-\d{2}-\d{2}\s*[-–—:]?\s*", "", t)
    t = re.sub(r"^Study\b\s*[:\-–—]?\s*", "", t, flags=re.I)
    t = re.sub(r"^Summary\s*[:\-–—]\s*", "", t, flags=re.I)
    return t.strip() or raw.strip()


def count_source_tables(lines: list[str]) -> int:
    n, in_code = 0, False
    for line in lines:
        if FENCE.match(line):
            in_code = not in_code
        elif not in_code and TABLE_SEP.match(line):
            n += 1
    return n


# --------------------------------------------------------------------------- #
# 2. HTML -> XHTML
# --------------------------------------------------------------------------- #

VOID = re.compile(
    r"<(area|base|br|col|embed|hr|img|input|link|meta|source|track|wbr)\b([^>]*?)\s*/?>", re.I
)
IMG = re.compile(r"<img\b[^>]*?/>", re.I)
XML_ENTITIES = {"amp", "lt", "gt", "quot", "apos"}


def to_xhtml(body: str) -> str:
    body = VOID.sub(lambda m: f"<{m.group(1).lower()}{m.group(2)} />", body)

    def img_to_text(m: re.Match) -> str:
        alt = re.search(r'alt="([^"]*)"', m.group(0))
        return f"<em>[Image: {alt.group(1)}]</em>" if alt and alt.group(1) else ""

    body = IMG.sub(img_to_text, body)  # external images can't be bundled reliably
    # Relative links (e.g. "url", "notes/x.md") point at files not in the EPUB -> keep text only.
    body = re.sub(
        r'<a\s+href="(?!https?:|mailto:|#)[^"]*"[^>]*>(.*?)</a>', r"\1", body, flags=re.S
    )

    def ent(m: re.Match) -> str:
        name = m.group(1)
        if name in XML_ENTITIES:
            return m.group(0)
        cp = name2codepoint.get(name)
        return f"&#{cp};" if cp else f"&amp;{name};"

    return re.sub(r"&([A-Za-z][A-Za-z0-9]*);", ent, body)


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


# --------------------------------------------------------------------------- #
# 3. Chapters + TOC
# --------------------------------------------------------------------------- #


def assign_heading_ids(body: str) -> tuple[str, list]:
    toc: list = []  # [title, id, [(sub_title, sub_id), ...]]
    state = {"h2": 0, "h3": 0}

    def repl(m: re.Match) -> str:
        level, inner = m.group(1), m.group(3)
        text = strip_tags(inner)
        if level == "2":
            state["h2"] += 1
            state["h3"] = 0
            hid = f"s{state['h2']}"
            toc.append([text, hid, []])
        else:
            state["h3"] += 1
            hid = f"s{state['h2']}-{state['h3']}"
            if toc:
                toc[-1][2].append((text, hid))
        return f'<h{level} id="{hid}">{inner}</h{level}>'

    body = re.sub(r"<h([23])(\s[^>]*)?>(.*?)</h\1>", repl, body, flags=re.S)
    return body, toc


def page(title: str, lang: str, inner: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>\n'
        f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" '
        f'xml:lang="{lang}" lang="{lang}">\n<head>\n<meta charset="UTF-8" />\n'
        f"<title>{html.escape(title)}</title>\n"
        '<link rel="stylesheet" type="text/css" href="style.css" />\n</head>\n<body>\n'
        f"{inner}\n</body>\n</html>\n"
    )


CSS = """\
body { font-family: Georgia, "Times New Roman", serif; line-height: 1.5; margin: 0 4%; }
h1, h2, h3, h4 { font-family: "Helvetica Neue", Arial, sans-serif; line-height: 1.25; }
h1 { font-size: 1.8em; margin: 1.2em 0 0.6em; }
h2 { font-size: 1.45em; margin: 1.6em 0 0.6em; border-bottom: 1px solid #ccc; padding-bottom: 0.2em; }
h3 { font-size: 1.2em; margin: 1.3em 0 0.4em; }
p { margin: 0.6em 0; text-align: left; }
ul, ol { margin: 0.5em 0 0.5em 1.4em; padding: 0; }
li { margin: 0.25em 0; }
blockquote { margin: 1em 0; padding: 0.4em 1em; border-left: 4px solid #999; background: #f4f4f4; font-style: italic; }
blockquote p { margin: 0.3em 0; }
table { border-collapse: collapse; width: 100%; margin: 1em 0; font-size: 0.92em; }
th, td { border: 1px solid #888; padding: 0.35em 0.5em; vertical-align: top; text-align: left; }
th { background: #e8e8e8; font-weight: bold; }
code { font-family: Menlo, Consolas, monospace; font-size: 0.9em; }
pre { white-space: pre-wrap; background: #f4f4f4; padding: 0.6em; border-radius: 4px; }
hr { border: 0; border-top: 1px solid #bbb; margin: 1.5em 0; }
mark { background: #fff3a3; }
.footnote { font-size: 0.85em; border-top: 1px solid #ccc; margin-top: 2em; }
nav ol { list-style: none; margin-left: 0; }
nav ol ol { margin-left: 1.2em; }
"""


# --------------------------------------------------------------------------- #
# 4. Build
# --------------------------------------------------------------------------- #


def build(src: Path, out: Path, title_arg: str | None, author_arg: str | None, lang_arg: str | None) -> int:
    raw = src.read_text(encoding="utf-8")
    meta, text = split_frontmatter(raw)

    lines = text.replace("\r\n", "\n").split("\n")
    source_tables = count_source_tables(lines)
    lines = add_blank_lines(normalize_list_indent(clean_lines(lines)))
    text = "\n".join(lines)

    h1 = re.search(r"^#\s+(.+?)\s*#*\s*$", text, re.M)
    title = title_arg or meta.get("title") or (clean_title(h1.group(1)) if h1 else src.stem)
    author = author_arg or meta.get("author") or meta.get("authors") or meta.get("creator") or "Unknown"
    lang = lang_arg or meta.get("lang") or meta.get("language") or "en"
    description = meta.get("description") or meta.get("source_url") or meta.get("source") or ""

    md = markdown.Markdown(
        extensions=["tables", "sane_lists", "fenced_code", "footnotes"],
        extension_configs={"footnotes": {"SEPARATOR": "-"}},
        output_format="xhtml",
    )
    body = to_xhtml(md.convert(text))
    body, toc = assign_heading_ids(body)

    # Split into chapters at each top-level <h2>.
    chunks = [c for c in re.split(r"(?=<h2[\s>])", body)]
    chapters = []  # (filename, title, html)
    if chunks and strip_tags(chunks[0]):
        chapters.append(("chap00.xhtml", title, chunks[0]))
    for i, chunk in enumerate(chunks[1:], start=1):
        chapters.append((f"chap{i:02d}.xhtml", toc[i - 1][0] if i - 1 < len(toc) else f"Part {i}", chunk))
    if not chapters:
        sys.exit("Input produced no content.")

    # Map every id to its chapter file, then rewrite cross-chapter #fragment links.
    id_file = {}
    for fname, _, chunk in chapters:
        for hid in re.findall(r'\sid="([^"]+)"', chunk):
            id_file[hid] = fname
    fixed = []
    for fname, ctitle, chunk in chapters:
        def relink(m: re.Match, here=fname) -> str:
            target = id_file.get(m.group(1))
            if target and target != here:
                return f'href="{target}#{m.group(1)}"'
            return m.group(0)
        fixed.append((fname, ctitle, re.sub(r'href="#([^"]+)"', relink, chunk)))
    chapters = fixed

    # ---- package documents ----
    book_id = f"urn:uuid:{uuid.uuid4()}"
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    esc = html.escape

    def href_for(hid: str) -> str:
        return f"{id_file.get(hid, 'chap01.xhtml')}#{hid}"

    nav_items = []
    if chapters[0][0] == "chap00.xhtml":
        nav_items.append(f'<li><a href="chap00.xhtml">{esc(title)}</a></li>')
    for t, hid, subs in toc:
        sub = ""
        if subs:
            sub = "<ol>" + "".join(f'<li><a href="{href_for(s)}">{esc(st)}</a></li>' for st, s in subs) + "</ol>"
        nav_items.append(f'<li><a href="{href_for(hid)}">{esc(t)}</a>{sub}</li>')
    nav = page(
        "Contents", lang,
        '<nav epub:type="toc" id="toc">\n<h1>Contents</h1>\n<ol>\n' + "\n".join(nav_items) + "\n</ol>\n</nav>",
    )

    play = [0]

    def nav_point(label: str, src_href: str, children: str = "") -> str:
        play[0] += 1
        return (
            f'<navPoint id="np{play[0]}" playOrder="{play[0]}"><navLabel><text>{esc(label)}</text></navLabel>'
            f'<content src="{src_href}"/>{children}</navPoint>'
        )

    points = []
    if chapters[0][0] == "chap00.xhtml":
        points.append(nav_point(title, "chap00.xhtml"))
    for t, hid, subs in toc:
        play[0] += 1
        me = play[0]
        kids = "".join(nav_point(st, href_for(s)) for st, s in subs)
        points.append(
            f'<navPoint id="np{me}" playOrder="{me}"><navLabel><text>{esc(t)}</text></navLabel>'
            f'<content src="{href_for(hid)}"/>{kids}</navPoint>'
        )
    ncx = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">\n'
        f'<head><meta name="dtb:uid" content="{book_id}"/></head>\n'
        f"<docTitle><text>{esc(title)}</text></docTitle>\n<navMap>\n" + "\n".join(points) + "\n</navMap>\n</ncx>\n"
    )

    manifest = [
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
        '<item id="css" href="style.css" media-type="text/css"/>',
    ]
    spine = []
    for fname, _, _ in chapters:
        cid = fname.replace(".xhtml", "")
        manifest.append(f'<item id="{cid}" href="{fname}" media-type="application/xhtml+xml"/>')
        spine.append(f'<itemref idref="{cid}"/>')
    desc_xml = f"<dc:description>{esc(description)}</dc:description>\n" if description else ""
    opf = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="{lang}">\n'
        '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f'<dc:identifier id="bookid">{book_id}</dc:identifier>\n'
        f"<dc:title>{esc(title)}</dc:title>\n"
        f"<dc:creator>{esc(author)}</dc:creator>\n"
        f"<dc:language>{lang}</dc:language>\n"
        f"<dc:date>{now.date().isoformat()}</dc:date>\n"
        f"{desc_xml}"
        f'<meta property="dcterms:modified">{now.strftime("%Y-%m-%dT%H:%M:%SZ")}</meta>\n'
        "</metadata>\n<manifest>\n" + "\n".join(manifest) + "\n</manifest>\n"
        '<spine toc="ncx">\n' + "\n".join(spine) + "\n</spine>\n</package>\n"
    )
    container = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>\n'
        "</container>\n"
    )

    files = {
        "META-INF/container.xml": container,
        "OEBPS/content.opf": opf,
        "OEBPS/nav.xhtml": nav,
        "OEBPS/toc.ncx": ncx,
        "OEBPS/style.css": CSS,
    }
    for fname, ctitle, chunk in chapters:
        files[f"OEBPS/{fname}"] = page(ctitle, lang, f'<section epub:type="chapter">\n{chunk}\n</section>')

    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        for name, data in files.items():
            z.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)

    # ---- self-checks ----
    problems = []
    for name, data in files.items():
        if name.endswith((".xhtml", ".opf", ".ncx", ".xml")):
            try:
                ET.fromstring(data.encode("utf-8"))
            except ET.ParseError as e:
                problems.append(f"XML not well-formed: {name}: {e}")

    out_tables = body.count("<table")
    if out_tables != source_tables:
        problems.append(f"Table count mismatch: source has {source_tables}, output has {out_tables}")

    prose = re.sub(r"<pre\b.*?</pre>|<code\b.*?</code>", "", body, flags=re.S)
    # Rendered headings like "<h2>1. Overview</h2>" legitimately start with "1. ";
    # keep their text on its own prefixed line so line-start checks skip them.
    prose = re.sub(r"<h[1-6][^>]*>", "\n§ ", prose)
    prose_text = html.unescape(re.sub(r"<[^>]+>", "", prose))
    leftovers = {
        "'**' bold markers": re.compile(r"\*\*"),
        "lines starting '- '": re.compile(r"^\s*[-+*] \S", re.M),
        "lines starting '1. '": re.compile(r"^\s*\d+\. \S", re.M),
        "table separators '| ---'": re.compile(r"\|\s*:?-{3,}"),
        "wiki-links '[['": re.compile(r"\[\["),
        "raw links '](...)'": re.compile(r"\]\((?:https?:|#|/)"),
        "raw headings '#'": re.compile(r"^#{1,6} \S", re.M),
    }
    for label, rx in leftovers.items():
        hits = rx.findall(prose_text)
        if hits:
            sample = next(
                (ln.strip() for ln in prose_text.splitlines() if rx.search(ln)), ""
            )[:90]
            problems.append(f"Leftover raw Markdown ({label}): {len(hits)} e.g. {sample!r}")

    words = len(re.findall(r"\w+", strip_tags(body)))
    print(f"EPUB written : {out}")
    print(f"Title/author : {title} / {author}")
    print(f"Chapters     : {len(chapters)}  (TOC entries: {len(toc)} H2, {sum(len(s) for _, _, s in toc)} H3)")
    print(f"Words        : {words:,}")
    print(f"Tables       : {out_tables} (source {source_tables})")

    epubcheck = shutil.which("epubcheck")
    if epubcheck:
        r = subprocess.run([epubcheck, str(out)], capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
        print("epubcheck    : " + (" | ".join(tail) if tail else f"exit {r.returncode}"))
        if r.returncode != 0:
            problems.append("epubcheck reported errors (see above)")
    else:
        print("epubcheck    : not installed (skipped)")

    if problems:
        print("\nCHECKS FAILED:")
        for p in problems:
            print("  - " + p)
        return 1
    print("\nAll checks passed.")
    return 0


def main() -> None:
    ap = argparse.ArgumentParser(description="Convert a Markdown note to EPUB 3.")
    ap.add_argument("input", type=Path)
    ap.add_argument("-o", "--output", type=Path)
    ap.add_argument("--title")
    ap.add_argument("--author")
    ap.add_argument("--lang")
    a = ap.parse_args()
    out = a.output or a.input.with_suffix(".epub")
    sys.exit(build(a.input, out, a.title, a.author, a.lang))


if __name__ == "__main__":
    main()
