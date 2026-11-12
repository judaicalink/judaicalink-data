"""Read the pages of haskala.net into blocks: headings, paragraphs, list items and figures, in page order.

blocks(html_text, start, end) -> list of Block(kind, level, text, links, figure); kind is "h" (level 1-6), "p", "li"
or "figure" (figure = {"src", "original", "caption", "credit", "alt"}). Text is whitespace-normalised; links are
(href, text) pairs. start and end are regular expressions for the part of the page to read (the content area of the
site generation).
"""

import html
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "dt", "dd", "td", "th", "caption", "blockquote"}
SKIP = {"script", "style", "noscript"}


@dataclass
class Block:
    kind: str
    level: int = 0
    text: str = ""
    links: list = field(default_factory=list)
    figure: dict = None
    bold: bool = False   # the whole text is bold (a heading set as bold text)


def norm(s):
    return re.sub(r"\s+", " ", html.unescape(s).replace("\xa0", " ")).strip()


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.cur = None      # [kind, level, parts, links, bold_parts]
        self.skip = 0
        self.link = None
        self.bold = 0
        self.fig = None
        self.figpart = None

    def flush(self):
        if self.cur:
            kind, level, parts, links, bparts = self.cur
            text = norm("".join(parts))
            if text:
                bold = norm("".join(bparts)) == text
                self.out.append(Block(kind, level, text, links, bold=bold))
        self.cur = None

    def start(self, kind, level=0):
        self.flush()
        self.cur = [kind, level, [], [], []]

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP:
            self.skip += 1
            return
        if tag == "figure":
            self.flush()
            self.fig = {"src": None, "original": None, "caption": "", "credit": "", "alt": "", "lightbox": ""}
            return
        if self.fig is not None:
            if tag == "img":
                self.fig["src"] = self.fig["src"] or a.get("src")
                self.fig["alt"] = self.fig["alt"] or norm(a.get("alt") or "")
            elif tag == "a" and a.get("data-original"):
                self.fig["original"] = a["data-original"]
                self.fig["lightbox"] = norm(a.get("data-caption") or "")
            cls = a.get("class") or ""
            if "caption--author" in cls:
                self.figpart = "credit"
            elif "caption--description" in cls:
                self.figpart = "caption"
            return
        if tag in BLOCK:
            self.start("h" if tag[0] == "h" and tag[1:].isdigit() else ("li" if tag == "li" else "p"),
                       int(tag[1]) if tag[0] == "h" and tag[1:].isdigit() else 0)
        elif tag == "br" and self.cur:
            self.cur[2].append(" ")
        elif tag == "img" and a.get("src"):
            # an image outside a figure (older pages): a figure of its own
            self.flush()
            self.out.append(Block("figure", figure={"src": a["src"], "original": None, "caption": "",
                                                    "credit": "", "alt": norm(a.get("alt") or ""),
                                                    "lightbox": ""}))
        elif tag == "a" and a.get("href"):
            if not self.cur:
                self.start("p")
            self.link = [a["href"], []]
        elif tag in ("b", "strong"):
            self.bold += 1

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip -= 1
            return
        if tag == "figure" and self.fig is not None:
            self.out.append(Block("figure", figure={k: (norm(v) if isinstance(v, str) and k in ("caption", "credit")
                                                        else v) for k, v in self.fig.items()}))
            self.fig = None
            self.figpart = None
            return
        if self.fig is not None:
            if tag == "div":
                self.figpart = None
            return
        if tag == "a" and self.link:
            if self.cur:
                self.cur[3].append((self.link[0], norm("".join(self.link[1]))))
            self.link = None
        elif tag in ("b", "strong"):
            self.bold = max(0, self.bold - 1)
        elif tag in BLOCK:
            self.flush()

    def handle_data(self, data):
        if self.skip:
            return
        if self.fig is not None:
            if self.figpart:
                self.fig[self.figpart] += data
            return
        if not self.cur:
            if not data.strip():
                return
            self.start("p")
        self.cur[2].append(data)
        if self.bold:
            self.cur[4].append(data)
        if self.link:
            self.link[1].append(data)

    def close(self):
        super().close()
        self.flush()


def blocks(text, start=None, end=None):
    if start:
        m = re.search(start, text)
        text = text[m.start():] if m else text
    if end:
        m = re.search(end, text)
        text = text[:m.start()] if m else text
    p = _Parser()
    p.feed(text)
    p.close()
    return p.out


def potsdam(text):
    """The content of a page of the current site (TYPO3): the <main> element."""
    return blocks(text, r"<main\b", r"</main>")


def updated(text):
    """The 'Letzte Aktualisierung' (last update) date of a page of the current site, as given (dd.mm.yyyy)."""
    m = re.search(r"(?:Letzte Aktualisierung|Last updated?):?(?:&nbsp;|\s)*(\d{1,2}\.\d{1,2}\.\d{4})", text)
    return m.group(1) if m else None
