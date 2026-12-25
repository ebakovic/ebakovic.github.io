#!/usr/bin/env python3
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse


class InlineHTMLParser(HTMLParser):
    def __init__(self, styles=None):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.format_stack = []
        self.styles = styles or {}

    def handle_starttag(self, tag, attrs):
        if tag == "span":
            classes = set(dict(attrs).get("class", "").split())
            declarations = " ".join(self.styles.get(class_name, "") for class_name in classes)
            opened = []
            if "font-style:italic" in declarations:
                self.out.append("<i>")
                opened.append("</i>")
            if "vertical-align:super" in declarations:
                self.out.append("<sup>")
                opened.append("</sup>")
            self.format_stack.append(opened)
            return
        if tag == "a":
            href = dict(attrs).get("href", "")
            self.link = clean_url(href)
            self.out.append('<a href="' + html.escape(self.link, quote=True) + '">')

    def handle_endtag(self, tag):
        if tag == "span":
            for closing in reversed(self.format_stack.pop()):
                self.out.append(closing)
            return
        if tag == "a":
            self.out.append("</a>")
            self.link = None

    def handle_data(self, data):
        self.out.append(html.escape(data, quote=False))


class TextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def clean_url(url):
    while url.startswith("https://www.google.com/url?"):
        query = parse_qs(urlparse(url).query)
        if "q" not in query:
            break
        url = unquote(query["q"][0])
    return url


def google_style_map(raw):
    return {
        class_name: declarations
        for class_name, declarations in re.findall(r"\.([A-Za-z0-9_-]+)\{([^}]+)\}", raw)
    }


def clean_html(raw, styles=None):
    parser = InlineHTMLParser(styles)
    parser.feed(raw)
    return "".join(parser.out).strip()


def plain_text(raw):
    parser = TextParser()
    parser.feed(raw)
    return " ".join("".join(parser.parts).split()).strip()


def slug(value):
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def main():
    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    raw = source.read_text()
    styles = google_style_map(raw)
    entries = []
    section = None
    for match in re.finditer(r"<(h2|p)\b.*?</\1>", raw, re.S):
        tag = match.group(1)
        raw_html = match.group(0)
        text = plain_text(raw_html)
        if not text:
            continue
        if tag == "h2" and not re.match(r"^[A-Z][a-z]+.*\d{4}", text):
            section = text
            continue
        if text.startswith("Works by Eric Bakovi"):
            continue
        title_match = re.search(r"[“”]([^“”]+)[“”]", text)
        title = title_match.group(1).strip() if title_match else text.split(".")[1].strip() if "." in text else text
        year_match = re.search(r"\b(19|20)\d{2}\b", text)
        year = int(year_match.group(0)) if year_match else None
        id_source = f"{text.split('.')[0]}-{year or ''}-{title}"
        entry_id = slug(id_source)[:80]
        if any(entry["id"] == entry_id for entry in entries):
            entry_id = f"{entry_id}-{len(entries)}"
        entries.append({
            "id": entry_id,
            "section": section or "Works",
            "year": year,
            "text": text,
            "citation": clean_html(raw_html, styles),
        })

    grouped = []
    for entry in entries:
        if not grouped or grouped[-1]["title"] != entry["section"]:
            grouped.append({"title": entry["section"], "entries": []})
        grouped[-1]["entries"].append(entry)
    output.write_text(json.dumps({"sections": grouped}, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
