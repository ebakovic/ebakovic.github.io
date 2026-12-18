#!/usr/bin/env python3
import json
import re
import subprocess
import sys
from pathlib import Path


SECTION_TYPE = {
    "Book": "book",
    "Dissertation": "phdthesis",
    "Edited volume": "book",
    "Journal articles": "article",
    "Book chapters": "incollection",
    "Conference proceedings": "inproceedings",
    "Review and other invited articles": "article",
    "Working papers and other works": "unpublished",
}


def field(name, value):
    value = value.replace("{", "").replace("}", "").strip()
    if not value:
        return ""
    return f"  {name} = {{{value}}}"


def parse_citation(text, section):
    year_match = re.search(r"\b(19|20)\d{2}\b", text)
    year = year_match.group(0) if year_match else ""
    title_match = re.search(r"[“”]([^“”]+)[“”]", text)
    if title_match:
        title = title_match.group(1).strip().rstrip(".")
        authors = text[: title_match.start()].strip().rstrip(". ")
        authors = re.sub(r"\s+\b(19|20)\d{2}\b$", "", authors).strip().rstrip(". ")
        after_title = text[title_match.end():].strip()
    else:
        if year:
            prefix, rest = text.split(year, 1)
            authors = prefix.strip().rstrip(". ")
            rest = rest.lstrip(". ")
            title = rest.split(".")[0].strip()
            after_title = rest[len(title):].strip()
        else:
            authors, rest = text.split(".", 1)
            title = rest.split(".")[0].strip()
            after_title = rest[len(title):].strip()

    doi_match = re.search(r"doi:([^\s\[\]]+)", after_title)
    doi = doi_match.group(1).rstrip(".") if doi_match else ""
    pages_match = re.search(r"pp\.\s*([0-9]+[-–][0-9]+)", after_title)
    pages = pages_match.group(1) if pages_match else ""
    url_match = re.search(r"https?://\S+", after_title)
    url = url_match.group(0).rstrip("].") if url_match else ""

    if section in ("Journal articles", "Review and other invited articles"):
        container_name = "journal"
    elif section in ("Book chapters", "Conference proceedings"):
        container_name = "booktitle"
    else:
        container_name = "howpublished"

    container = ""
    if container_name != "howpublished":
        container_part = after_title
        container_part = re.split(r"\.\s+doi:", container_part)[0]
        container_part = re.split(r",\s*pp\.", container_part)[0]
        container_part = re.split(r"\s+doi:", container_part)[0]
        container_part = re.split(r"\s*\[", container_part)[0]
        container_part = container_part.strip(" .,")
        container = re.sub(r"^In\s+", "", container_part).strip()

    return {
        "author": authors,
        "title": title,
        "year": year,
        container_name: container,
        "pages": pages,
        "doi": doi,
        "url": url,
    }


def bibtex_entry(entry_id, entry_type, fields):
    lines = [f"@{entry_type}{{{entry_id},"]
    for name, value in fields.items():
        line = field(name, value)
        if line:
            lines.append(line + ",")
    if lines[-1].endswith(","):
        lines[-1] = lines[-1][:-1]
    lines.append("}")
    return "\n".join(lines) + "\n"


def doi_bibtex(doi, entry_id):
    result = subprocess.run(
        ["curl", "-LsH", "Accept: application/x-bibtex", f"https://doi.org/{doi}"],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    bibtex = result.stdout.strip()
    return re.sub(r"(@\w+)\{[^,]+,", r"\1{" + entry_id + ",", bibtex, count=1) + "\n"


def main():
    data_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    output_dir.mkdir(parents=True, exist_ok=True)
    data = json.loads(data_path.read_text())
    all_entries = []

    for section in data["sections"]:
        for entry in section["entries"]:
            doi_match = re.search(r"doi:([^\s\[\]]+)", entry["text"])
            doi = doi_match.group(1).rstrip(".") if doi_match else ""
            if doi:
                try:
                    bibtex = doi_bibtex(doi, entry["id"])
                except Exception as exc:
                    print(f"DOI fetch failed for {entry['id']}: {exc}", file=sys.stderr)
                    bibtex = bibtex_entry(
                        entry["id"],
                        SECTION_TYPE.get(section["title"], "misc"),
                        parse_citation(entry["text"], section["title"]),
                    )
            else:
                bibtex = bibtex_entry(
                    entry["id"],
                    SECTION_TYPE.get(section["title"], "misc"),
                    parse_citation(entry["text"], section["title"]),
                )
            (output_dir / f"{entry['id']}.bib").write_text(bibtex)
            all_entries.append(bibtex)

    (output_dir / "works.bib").write_text("\n".join(all_entries))


if __name__ == "__main__":
    main()
