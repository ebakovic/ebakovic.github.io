#!/usr/bin/env python3
import html
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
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


MANUAL = {
    "alber-birgit-2015-2015": ("article", {
        "author": "Alber, Birgit",
        "title": "Review of Blocking and complementarity in phonological theory",
        "journal": "Phonology",
        "volume": "32",
        "number": "2",
        "pages": "326-336",
        "year": "2015",
        "doi": "10.1017/S0952675715000196",
    }),
    "bakovi-eric-2000-2000": ("phdthesis", {
        "author": "Baković, Eric",
        "title": "Harmony, Dominance and Control",
        "school": "Rutgers, The State University of New Jersey",
        "year": "2000",
        "doi": "10.7282/T3TQ60BJ",
        "url": "https://rucore.libraries.rutgers.edu/rutgers-lib/38465/",
    }),
    "bakovi-eric-2013-2013": ("book", {
        "author": "Baković, Eric",
        "title": "Blocking and complementarity in phonological theory",
        "series": "Advances in Optimality Theory",
        "publisher": "University of Toronto Press",
        "year": "2013",
        "isbn": "9781845533366",
    }),
    "bakovi-eric-junko-ito-and-john-j-2006-mccarthy-eds": ("book", {
        "editor": "Baković, Eric and Ito, Junko and McCarthy, John J.",
        "title": "Wondering at the Natural Fecundity of Things: Essays in Honor of Alan Prince",
        "publisher": "University of California eScholarship Repository and BookSurge Publishing",
        "year": "2006",
        "isbn": "1419646796",
    }),
    "mccollum-adam-g-on-the-inevitability-of-non-myopic-harmony": ("article", {
        "author": "McCollum, Adam G. and Baković, Eric and Mai, Anna",
        "title": "On the inevitability of non-myopic harmony",
        "journal": "Phonology",
        "note": "To appear in Michela Russo and Rachel Walker (eds.), “Metaphony and Umlaut: Theoretical Issues”",
        "year": "forthcoming",
    }),
    "bakovi-eric-2005-vowel-harmony-and-stem-identity": ("article", {
        "author": "Baković, Eric",
        "title": "Vowel harmony and stem identity",
        "journal": "Lingua(GEM)",
        "volume": "2",
        "number": "2",
        "pages": "77-132",
        "note": "Phonology: theory and analysis",
        "year": "2005",
    }),
    "bakovi-eric-and-lev-blumenfeld-process-interactions": ("incollection", {
        "author": "Baković, Eric and Blumenfeld, Lev",
        "title": "Process interactions",
        "booktitle": "The Cambridge Handbook of Phonology",
        "edition": "2",
        "publisher": "Cambridge University Press",
        "note": "To appear",
        "year": "forthcoming",
    }),
    "bakovi-eric-and-lev-blumenfeld-2024-a-formal-typology-of-process-interactions": ("article", {
        "author": "Baković, Eric and Blumenfeld, Lev",
        "title": "A formal typology of process interactions",
        "journal": "Phonological Data and Analysis",
        "volume": "6",
        "number": "3",
        "pages": "1-43",
        "year": "2024",
        "doi": "10.3765/pda.v6art3.83",
    }),
    "bakovi-eric-and-lev-blumenfeld-2019-rule-interaction-conversion-operations": ("article", {
        "author": "Baković, Eric and Blumenfeld, Lev",
        "title": "Rule interaction conversion operations",
        "journal": "Loquens",
        "volume": "6",
        "number": "2",
        "pages": "e062",
        "year": "2019",
        "doi": "10.3989/loquens.2019.062",
    }),
    "bakovi-eric-jeffrey-heinz-and-jonathan-rawski-2022-phonological-abstractness-in-": ("incollection", {
        "author": "Baković, Eric and Heinz, Jeffrey and Rawski, Jonathan",
        "title": "Phonological abstractness in the mental lexicon",
        "editor": "Papafragou, Anna and Trueswell, John and Gleitman, Lila",
        "booktitle": "The Oxford Handbook of the Mental Lexicon",
        "publisher": "Oxford University Press",
        "address": "Oxford",
        "pages": "11-32",
        "year": "2022",
        "doi": "10.1093/oxfordhb/9780198845003.013.14",
    }),
    "bakovi-eric-1998-spanish-codas-and-overapplication": ("incollection", {
        "author": "Baković, Eric",
        "title": "Spanish codas and overapplication",
        "editor": "Schwegler, Armin and Tranel, Bernard and Uribe-Etxebarria, Miriam",
        "booktitle": "Romance Linguistics: Theoretical Perspectives",
        "publisher": "John Benjamins",
        "address": "Amsterdam/Philadelphia",
        "pages": "13-23",
        "year": "1998",
        "doi": "10.1075/cilt.160.03bak",
    }),
    "bakovi-eric-2009-abstractness-and-motivation-in-phonological-theory": ("article", {
        "author": "Baković, Eric",
        "title": "Abstractness and motivation in phonological theory",
        "journal": "Studies in Hispanic and Lusophone Linguistics",
        "volume": "2",
        "number": "1",
        "pages": "183-198",
        "year": "2009",
        "doi": "10.1515/shll-2009-1041",
    }),
    "bakovi-eric-2017-review-of-harmonic-grammar-and-harmonic-serialism": ("article", {
        "author": "Baković, Eric",
        "title": "Review of Harmonic Grammar and Harmonic Serialism",
        "journal": "Phonology",
        "volume": "34",
        "number": "3",
        "pages": "651-658",
        "year": "2017",
        "doi": "10.1017/S0952675717000318",
    }),
    "bakovi-eric-2017-apparent-sufficiently-similar-degemination-in-catalan-is-due-to": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "Apparent “sufficiently similar” degemination in Catalan is due to coalescence",
        "booktitle": "Proceedings of the 91st Annual Meeting of the Linguistic Society of America",
        "volume": "2",
        "number": "1",
        "pages": "4",
        "year": "2017",
        "doi": "10.3765/plsa.v2i0.4037",
    }),
    "bakovi-eric-and-lev-blumenfeld-2018-overapplication-conversion": ("incollection", {
        "author": "Baković, Eric and Blumenfeld, Lev",
        "title": "Overapplication conversion",
        "editor": "Bennett, Ryan and Angeles, Andrew and Brasoveanu, Adrian and Buckley, Dhyana and Kalivoda, Nick and Kawahara, Shigeto and McGuire, Grant and Padgett, Jaye",
        "booktitle": "Hana-bana: A Festschrift for Junko Itô and Armin Mester",
        "publisher": "University of California, Santa Cruz",
        "address": "Santa Cruz, CA",
        "year": "2018",
    }),
    "bakovi-eric-2006-elsewhere-effects-in-optimality-theory": ("incollection", {
        "author": "Baković, Eric",
        "title": "Elsewhere effects in Optimality Theory",
        "editor": "Baković, Eric and Ito, Junko and McCarthy, John J.",
        "booktitle": "Wondering at the Natural Fecundity of Things: Essays in Honor of Alan Prince",
        "publisher": "University of California eScholarship Repository and BookSurge Publishing",
        "pages": "23-70",
        "year": "2006",
    }),
    "bakovi-eric-and-edward-keer-2001-optionality-and-ineffability": ("incollection", {
        "author": "Baković, Eric and Keer, Edward",
        "title": "Optionality and ineffability",
        "editor": "Legendre, Géraldine and Vikner, Sten and Grimshaw, Jane",
        "booktitle": "Optimality Theoretic Syntax",
        "publisher": "MIT Press",
        "address": "Cambridge, MA",
        "pages": "97-112",
        "isbn": "9780262621380",
        "year": "2001",
    }),
    "bakovi-eric-1998-optimality-and-inversion-in-spanish": ("incollection", {
        "author": "Baković, Eric",
        "title": "Optimality and inversion in Spanish",
        "editor": "Barbosa, Pilar and Fox, Danny and Hagstrom, Paul and McGinnis, Martha and Pesetsky, David",
        "booktitle": "Is the Best Good Enough? Optimality and Competition in Syntax",
        "publisher": "MITWPL and MIT Press",
        "address": "Cambridge, MA",
        "pages": "35-58",
        "isbn": "9780262522496",
        "year": "1998",
    }),
    "bakovi-eric-1995-geminate-shortening-in-fula": ("incollection", {
        "author": "Baković, Eric",
        "title": "Geminate shortening in Fula",
        "editor": "Akinlabi, Akinbiyi",
        "booktitle": "Theoretical Approaches to African Linguistics",
        "publisher": "Africa World Press",
        "address": "Princeton, NJ",
        "pages": "239-254",
        "isbn": "9780865434639",
        "year": "1995",
    }),
    "bakovi-eric-2009-local-blocking-and-minimal-violation": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "Local blocking and minimal violation",
        "booktitle": "Proceedings of CLS 45",
        "volume": "2",
        "publisher": "Chicago Linguistic Society",
        "address": "Chicago, IL",
        "pages": "1-10",
        "year": "2009",
    }),
    "bakovi-eric-2004-partial-identity-avoidance-as-cooperative-interaction": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "Partial identity avoidance as cooperative interaction",
        "booktitle": "Proceedings of WECOL 2004",
        "publisher": "Department of Linguistics, California State University, Fresno",
        "address": "Fresno, CA",
        "pages": "13-25",
        "year": "2004",
    }),
    "bakovi-eric-2002-on-the-logic-of-conditional-grounding": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "On the logic of conditional grounding",
        "booktitle": "Proceedings of CLS 37",
        "volume": "1",
        "publisher": "Chicago Linguistic Society",
        "address": "Chicago, IL",
        "pages": "45-51",
        "year": "2002",
    }),
    "bakovi-eric-and-colin-wilson-2001-transparency-strict-locality-and-targeted-cons": ("inproceedings", {
        "author": "Baković, Eric and Wilson, Colin",
        "title": "Transparency, strict locality, and targeted constraints",
        "booktitle": "Proceedings of WCCFL 19",
        "publisher": "Cascadilla Press",
        "address": "Somerville, MA",
        "pages": "43-56",
        "year": "2001",
    }),
    "bakovi-eric-2001-nasal-place-neutralization-in-spanish": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "Nasal place neutralization in Spanish",
        "booktitle": "Proceedings of the 24th Annual Penn Linguistics Colloquium",
        "series": "Penn Working Papers in Linguistics 7.1",
        "publisher": "University of Pennsylvania",
        "address": "Philadelphia, PA",
        "pages": "1-12",
        "year": "2001",
    }),
    "bakovi-eric-1999-assimilation-to-the-unmarked": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "Assimilation to the unmarked",
        "booktitle": "Proceedings of the 23rd Annual Penn Linguistics Colloquium",
        "series": "Penn Working Papers in Linguistics 6.1",
        "publisher": "University of Pennsylvania",
        "address": "Philadelphia, PA",
        "pages": "1-16",
        "year": "1999",
    }),
    "keer-edward-and-eric-bakovi-1999-have-faith-in-syntax": ("inproceedings", {
        "author": "Keer, Edward and Baković, Eric",
        "title": "Have faith in syntax",
        "booktitle": "Proceedings of WCCFL 16",
        "publisher": "CSLI Publications",
        "address": "Stanford, CA",
        "pages": "255-269",
        "isbn": "9781575861425",
        "year": "1999",
    }),
    "bakovi-eric-1997-quantitative-adjustments-in-yupik": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "Quantitative adjustments in Yupik",
        "booktitle": "Proceedings of WCCFL 15",
        "publisher": "CSLI Publications",
        "address": "Stanford, CA",
        "pages": "17-32",
        "isbn": "9781575860787",
        "year": "1997",
    }),
    "bakovi-eric-1994-strong-onsets-and-spanish-fortition": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "Strong onsets and Spanish fortition",
        "booktitle": "Proceedings of the 6th Annual Student Conference in Linguistics",
        "series": "MIT Working Papers in Linguistics 23",
        "publisher": "Massachusetts Institute of Technology",
        "address": "Cambridge, MA",
        "pages": "21-39",
        "year": "1994",
    }),
    "bakovi-eric-1992-maiduan-noun-phrase-structure": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "Maiduan noun phrase structure",
        "booktitle": "Papers from the 1992 Hokan-Penutian Languages Conference",
        "series": "SIUC Occasional Papers on Linguistics 17",
        "publisher": "Southern Illinois University",
        "address": "Carbondale, IL",
        "pages": "53-60",
        "year": "1992",
    }),
    "bakovi-eric-2010-complementizers-faithfulness-and-optionality": ("article", {
        "author": "Baković, Eric",
        "title": "Complementizers, faithfulness, and optionality",
        "journal": "Revista Virtual de Estudos da Linguagem (ReVEL)",
        "volume": "8",
        "number": "4",
        "pages": "248-260",
        "year": "2010",
    }),
    "bakovi-eric-2004-review-of-vowel-harmony-and-correspondence-theory": ("article", {
        "author": "Baković, Eric",
        "title": "Review of Vowel Harmony and Correspondence Theory",
        "journal": "LINGUIST List",
        "volume": "15",
        "number": "1267",
        "year": "2004",
    }),
    "bakovi-eric-and-edward-keer-2000-review-of-the-prosody-morphology-interface": ("article", {
        "author": "Baković, Eric and Keer, Edward",
        "title": "Review of The Prosody-Morphology Interface",
        "journal": "Phonology",
        "volume": "17",
        "number": "3",
        "pages": "484-494",
        "year": "2000",
    }),
    "nelson-scott-and-eric-bakovi-2026-feature-spreading-redundancy-and-blocking-beha": ("unpublished", {
        "author": "Nelson, Scott and Baković, Eric",
        "title": "Feature spreading, redundancy, and blocking behavior",
        "year": "2026",
        "note": "Revised version. Lingbuzz/009295",
    }),
    "bakovi-eric-2025-when-harmony-fails-markedness-prevails": ("incollection", {
        "author": "Baković, Eric",
        "title": "When harmony fails, markedness prevails",
        "booktitle": "DougSchrift: A Collection of Squibs and Puzzles presented to Doug Pulleyblank",
        "publisher": "University of British Columbia",
        "address": "Vancouver, BC",
        "year": "2025",
    }),
    "meinhardt-eric-anna-mai-eric-bakovi-and-adam-g-2021-on-the-proper-treatment-of-w": ("incollection", {
        "author": "Meinhardt, Eric and Mai, Anna and Baković, Eric and McCollum, Adam G.",
        "title": "On the proper treatment of weak determinism: Subsequentiality and simultaneous application in phonological maps",
        "editor": "Jung, Dukho and Demir, Neşe and Kaldhol, Nina Hagen and Chai, Yuan",
        "booktitle": "San Diego Linguistics Papers 9",
        "publisher": "Department of Linguistics, UC San Diego",
        "address": "San Diego, CA",
        "year": "2021",
    }),
    "mccollum-adam-g-2018-the-expressivity-of-segmental-phonology-and-the-definition-": ("unpublished", {
        "author": "McCollum, Adam G. and Baković, Eric and Mai, Anna and Meinhardt, Eric",
        "title": "The expressivity of segmental phonology and the definition of weak determinism",
        "year": "2018",
        "note": "Lingbuzz/004197",
    }),
    "bakovi-eric-2015-four-distributional-arguments": ("incollection", {
        "author": "Baković, Eric",
        "title": "Four distributional arguments",
        "editor": "Baković, Eric",
        "booktitle": "Short ’schrift for Alan Prince",
        "publisher": "princeshortschrift.wordpress.com",
        "year": "2015",
    }),
    "bakovi-eric-2011-william-f-shipley-1921-2011": ("article", {
        "author": "Baković, Eric",
        "title": "William F. Shipley, 1921–2011",
        "journal": "LINGUIST List",
        "volume": "22",
        "number": "1105",
        "year": "2011",
    }),
    "bakovi-eric-2003-vowel-harmony-and-stem-identity": ("incollection", {
        "author": "Baković, Eric",
        "title": "Vowel harmony and stem identity",
        "editor": "Kirby, James and Li, Alex and McPherson, Erin and Rohde, Hannah and Rose, Sharon and Tsujimura, Mimu",
        "booktitle": "San Diego Linguistics Papers 1",
        "publisher": "Department of Linguistics, UC San Diego",
        "address": "San Diego, CA",
        "year": "2003",
    }),
    "bakovi-eric-2000-the-conspiracy-of-turkish-vowel-harmony": ("incollection", {
        "author": "Baković, Eric",
        "title": "The conspiracy of Turkish vowel harmony",
        "editor": "Chung, Sandra and McCloskey, James and Sanders, Nathan",
        "booktitle": "Jorge Hankamer WebFest",
        "publisher": "University of California, Santa Cruz",
        "address": "Santa Cruz, CA",
        "year": "2000",
    }),
    "bakovi-eric-1999-deletion-insertion-and-symmetrical-identity": ("incollection", {
        "author": "Baković, Eric",
        "title": "Deletion, insertion, and symmetrical identity",
        "editor": "Vaux, Bert and Kuno, Susumu",
        "booktitle": "Harvard Working Papers in Linguistics 7",
        "publisher": "Department of Linguistics, Harvard University",
        "address": "Cambridge, MA",
        "pages": "27-38",
        "year": "1999",
    }),
    "bakovi-eric-1998-unbounded-stress-and-factorial-typology": ("incollection", {
        "author": "Baković, Eric",
        "title": "Unbounded stress and factorial typology",
        "editor": "Artstein, Ron and Holler, Madeline",
        "booktitle": "Rutgers Linguistics Working Papers 1",
        "publisher": "Department of Linguistics, Rutgers University",
        "address": "New Brunswick, NJ",
        "pages": "15-28",
        "year": "1998",
    }),
    "bakovi-eric-1997-complementizers-faithfulness-and-optionality": ("unpublished", {
        "author": "Baković, Eric",
        "title": "Complementizers, faithfulness, and optionality",
        "year": "1997",
        "note": "ROA-212",
    }),
    "bakovi-eric-1996-foot-harmony-and-quantitative-adjustments": ("unpublished", {
        "author": "Baković, Eric",
        "title": "Foot harmony and quantitative adjustments",
        "year": "1996",
        "note": "ROA-168",
    }),
    "bakovi-eric-1995-a-markedness-subhierarchy-in-syntax-optimality-and-inversion-in": ("unpublished", {
        "author": "Baković, Eric",
        "title": "A markedness subhierarchy in syntax: optimality and inversion in Spanish",
        "year": "1995",
        "note": "ROA-80",
    }),
    "bakovi-eric-2014-phonology-and-phonological-theory": ("incollection", {
        "author": "Baković, Eric",
        "title": "Phonology and phonological theory",
        "editor": "Goldrick, Matthew and Ferreira, Victor and Miozzo, Michele",
        "booktitle": "The Oxford Handbook of Language Production",
        "publisher": "Oxford University Press",
        "address": "Oxford",
        "pages": "199-209",
        "year": "2014",
        "doi": "10.1093/oxfordhb/9780199735471.013.002",
    }),
    "bakovi-eric-2011-opacity-and-ordering": ("incollection", {
        "author": "Baković, Eric",
        "title": "Opacity and ordering",
        "editor": "Goldsmith, John A. and Riggle, Jason and Yu, Alan C.L.",
        "booktitle": "The Handbook of Phonological Theory",
        "edition": "2",
        "publisher": "Wiley-Blackwell",
        "address": "London",
        "pages": "40-67",
        "year": "2011",
        "doi": "10.1002/9781444343069.ch2",
    }),
    "bakovi-eric-2004-unbounded-stress-and-factorial-typology": ("incollection", {
        "author": "Baković, Eric",
        "title": "Unbounded stress and factorial typology",
        "editor": "McCarthy, John J.",
        "booktitle": "Optimality Theory in Phonology: A Reader",
        "publisher": "Blackwell",
        "address": "London",
        "pages": "202-214",
        "year": "2004",
        "doi": "10.1002/9780470756171.ch10",
    }),
    "nelson-scott-and-eric-bakovi-2024-underspecification-without-underspecified-repr": ("inproceedings", {
        "author": "Nelson, Scott and Baković, Eric",
        "title": "Underspecification without underspecified representations",
        "booktitle": "Society for Computation in Linguistics",
        "volume": "7",
        "number": "1",
        "pages": "352-356",
        "year": "2024",
        "doi": "10.7275/scil.2227",
    }),
    "bakovi-eric-and-wm-2023-faithfulness-and-underspecification": ("inproceedings", {
        "author": "Baković, Eric and Bennett, Wm. G.",
        "title": "Faithfulness and underspecification",
        "booktitle": "Proceedings of the 2022 Annual Meeting on Phonology",
        "year": "2022",
        "doi": "10.3765/amp.v10i0.5456",
    }),
    "bakovi-eric-and-anna-mai-2021-comparing-positional-licensing-patterns-in-hg-and-": ("inproceedings", {
        "author": "Baković, Eric and Mai, Anna",
        "title": "Comparing positional licensing patterns in HG and OT",
        "booktitle": "Supplemental Proceedings of the 2020 Annual Meeting on Phonology",
        "year": "2020",
        "doi": "10.3765/amp.v9i0.4928",
    }),
    "mai-anna-and-eric-bakovi-2020-cumulative-constraint-interaction-and-the-equalize": ("inproceedings", {
        "author": "Mai, Anna and Baković, Eric",
        "title": "Cumulative constraint interaction and the equalizer of HG and OT",
        "booktitle": "Supplemental Proceedings of the 2019 Annual Meeting on Phonology",
        "year": "2019",
        "doi": "10.3765/amp.v8i0.4678",
    }),
    "bakovi-eric-2016-the-tunica-stress-conspiracy-revisited": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "The Tunica stress conspiracy revisited",
        "booktitle": "Supplemental Proceedings of the 2015 Annual Meeting on Phonology",
        "year": "2015",
        "doi": "10.3765/amp.v3i0.3687",
    }),
    "bakovi-eric-2016-exceptionality-in-spanish-stress": ("article", {
        "author": "Baković, Eric",
        "title": "Exceptionality in Spanish stress",
        "journal": "Catalan Journal of Linguistics",
        "volume": "15",
        "pages": "9-25",
        "year": "2016",
        "doi": "10.5565/rev/catjl.182",
    }),
    "bakovi-eric-2006-local-assimilation-and-constraint-interaction": ("incollection", {
        "author": "Baković, Eric",
        "title": "Local assimilation and constraint interaction",
        "booktitle": "The Cambridge Handbook of Phonology",
        "publisher": "Cambridge University Press",
        "address": "Cambridge",
        "pages": "335-352",
        "year": "2006",
        "doi": "10.1017/CBO9780511486371.015",
    }),
    "bakovi-eric-2002-vowel-harmony-and-cyclicity-in-eastern-nilotic": ("inproceedings", {
        "author": "Baković, Eric",
        "title": "Vowel harmony and cyclicity in Eastern Nilotic",
        "booktitle": "Proceedings of BLS 27",
        "publisher": "Berkeley Linguistics Society",
        "address": "Berkeley, CA",
        "pages": "1-12",
        "year": "2002",
        "doi": "10.3765/bls.v27i1.1116",
    }),
}

CACHE_PATH = Path(__file__).parent.parent / "bibtex-cache.json"


def load_cache():
    try:
        return json.loads(CACHE_PATH.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


def ascii_slug(value):
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z]", "", value).lower()


def citation_title(text):
    match = re.search(r"[“”\"']([^“”\"']+)[“”\"']", text)
    if match:
        return match.group(1).strip().rstrip(".")
    year = re.search(r"\b(19|20)\d{2}\b", text)
    if year:
        rest = text[year.end():].strip()
        return re.split(r"\.\s+", rest)[0].strip(" .,“”")
    parts = text.split(".", 1)
    return parts[1].strip(" .,“”") if len(parts) > 1 else text


def citation_year(text):
    match = re.search(r"\b(19|20)\d{2}\b", text)
    return match.group(0) if match else "forthcoming"


def first_title_word(title):
    words = re.findall(r"[A-Za-z][A-Za-z'’-]*", title)
    words = [word for word in words if word.lower() not in {"a", "an", "the"}]
    return ascii_slug(words[0]) if words else ""


def bib_key(entry):
    fields = entry["fields"]
    name_source = fields.get("author") or fields.get("editor") or entry["text"]
    surname = name_source.split(",")[0]
    return ascii_slug(surname) + citation_year(entry["text"]) + first_title_word(fields.get("title", citation_title(entry["text"])))


def parse_bibtex(raw):
    fields = {}
    for match in re.finditer(r"(\w+)\s*=\s*({.*?}|\".*?\"|\w+)", raw, re.S):
        name = match.group(1).lower()
        value = match.group(2).strip("{}\"")
        fields[name] = html.unescape(value).replace("<i>", "").replace("</i>", "").strip()
    return fields


def doi_bibtex(doi):
    result = subprocess.run(
        ["curl", "-LsH", "Accept: application/x-bibtex", f"https://doi.org/{doi}"],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    return result.stdout.strip()


def field(name, value):
    value = str(value).replace("{", "").replace("}", "").strip()
    if not value:
        return ""
    return f"  {name} = {{{value}}}"


def bibtex_entry(key, entry_type, fields):
    lines = [f"@{entry_type}{{{key},"]
    for name, value in fields.items():
        line = field(name, value)
        if line:
            lines.append(line + ",")
    if lines[-1].endswith(","):
        lines[-1] = lines[-1][:-1]
    lines.append("}")
    return "\n".join(lines) + "\n"


def main():
    data_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    output_dir.mkdir(parents=True, exist_ok=True)
    data = json.loads(data_path.read_text())
    all_entries = []
    keys = []
    keys_by_id = {}
    cache = load_cache()

    for section in data["sections"]:
        if "presentation" in section["title"].lower():
            continue

        for entry in section["entries"]:
            doi_match = re.search(r"doi:([^\s\[\]]+)", entry["text"])
            doi = doi_match.group(1).rstrip(".") if doi_match else ""
            fields = {}
            entry_type = SECTION_TYPE.get(section["title"], "misc")

            if doi:
                try:
                    raw = doi_bibtex(doi)
                    if not raw:
                        raise ValueError("empty DOI response")
                    fields = parse_bibtex(raw)
                    if section["title"] in ("Conference proceedings", "Book chapters") and "booktitle" not in fields and "journal" in fields:
                        fields["booktitle"] = fields.pop("journal")
                except Exception as exc:
                    cached = cache.get(entry["id"], "")
                    if cached:
                        fields = parse_bibtex(cached)
                    else:
                        print(f"DOI fetch failed for {entry['id']}: {exc}", file=sys.stderr)

            if entry["id"] in MANUAL:
                manual_type, manual_fields = MANUAL[entry["id"]]
                entry_type = manual_type
                fields = manual_fields

            if not fields:
                fields = {
                    "author": entry["text"].split(".")[0].strip(),
                    "title": citation_title(entry["text"]),
                    "year": citation_year(entry["text"]),
                }

            if "year" not in fields or section["title"] != "Journal articles":
                fields["year"] = citation_year(entry["text"])

            entry_key = bib_key({**entry, "fields": fields})
            keys.append(entry_key)
            bibtex = bibtex_entry(entry_key, entry_type, fields)
            keys_by_id[entry["id"]] = entry_key
            bib_path = output_dir / f"{entry_key}.bib"
            old_bib_path = output_dir / f"{entry['id']}.bib"
            if old_bib_path != bib_path:
                old_bib_path.unlink(missing_ok=True)
            bib_path.write_text(bibtex)
            all_entries.append(bibtex)

    collisions = [key for key, count in Counter(keys).items() if count > 1]
    if collisions:
        (output_dir / "key-collisions.txt").write_text("\n".join(collisions) + "\n")
        print(f"BibTeX key collisions: {', '.join(collisions)}", file=sys.stderr)

    (output_dir / "works.bib").write_text("\n".join(all_entries))
    (output_dir / "keys.json").write_text(json.dumps(keys_by_id, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
