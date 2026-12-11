"""Edition-specific parsers. Locators are scoped to the pinned edition."""
import io
import json
import re
import tarfile
import xml.etree.ElementTree as ET
import zipfile


def paragraphs(text, prefix="p"):
    return [(f"{prefix}{i}", p.strip()) for i, p in enumerate(
        re.split(r"\n[ \t]*\n+", text.strip()), 1) if p.strip()]


def sections(text, pattern, end=None):
    if end:
        text = text.split(end, 1)[0]
    matches = list(re.finditer(pattern, text, re.M))
    for i, match in enumerate(matches):
        stop = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        yield match[1], text[match.start():stop].strip()


def gutenberg(data):
    text = data.decode("utf-8-sig").replace("\r\n", "\n")
    return re.split(r"^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$",
                    text, flags=re.M)[1].strip()


def mormon(text):
    text = text[text.index("THE FIRST BOOK OF NEPHI HIS REIGN AND MINISTRY (1 Nephi)"):]
    books = (r"^ *(THE (?:FIRST BOOK OF NEPHI.*|SECOND BOOK OF NEPHI|"
             r"BOOK OF (?:JACOB|ENOS|JAROM|OMNI|MOSIAH|ALMA|HELAMAN|MORMON|ETHER|MORONI)|"
             r"WORDS OF MORMON)|THIRD BOOK OF NEPHI|FOURTH NEPHI) *$")
    labels = ["1-nephi", "2-nephi", "jacob", "enos", "jarom", "omni", "words-of-mormon",
              "mosiah", "alma", "helaman", "3-nephi", "4-nephi", "mormon", "ether", "moroni"]
    for book, (_, body) in zip(labels, sections(text, books), strict=True):
        verse = r"(?m)(?:(?<=^)|(?<= )|(?<=\n))(?:4 Nephi |3 Nephi |Alma |Helaman )?(\d+:\d+)\s+"
        matches = list(re.finditer(verse, body))
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(body)
            fragment = body[match.end():end].strip()
            yield f"{book}/{match[1]}", re.split(r"\n\s*\n", fragment, maxsplit=1)[0].strip()



APOCRYPHA_TITLES = {
    "The First Book of Esdras": "1-esdras",
    "The Second Book of Esdras": "2-esdras",
    "The Book of Tobit": "tobit",
    "The Book of Judith": "judith",
    "The Greek Additions to Esther": "additions-esther",
    "The Book of Wisdom": "wisdom",
    "The Book of Sirach (or Ecclesiasticus)": "sirach",
    "The Book of Baruch": "baruch",
    "The Epistle [or Letter] of Jeremiah [Jeremy]": "letter-jeremiah",
    "The Song of the Three Holy Children": "song-three-children",
    "The Book of Susanna [in Daniel]": "susanna",
    "The History of the Destruction of": "bel-and-dragon",
    "The Prayer of Manasses": "prayer-manasses",
    "The First Book of the Maccabees": "1-maccabees",
    "The Second Book of the Maccabees": "2-maccabees",
}


def apocrypha(text):
    headings = "|".join(map(re.escape, APOCRYPHA_TITLES))
    books = list(sections(text, rf"^({headings})$"))
    if [heading for heading, _ in books] != list(APOCRYPHA_TITLES):
        raise ValueError("The Gutenberg Apocrypha book headings changed")
    for heading, block in books:
        book = APOCRYPHA_TITLES[heading]
        body = block.split("\n", 1)[1]
        pattern = r"^(\d+) " if book == "song-three-children" else r"^(\d+:\d+) "
        if book == "prayer-manasses":
            yield f"{book}/prayer", body.strip()
            continue
        first = re.search(pattern, body, re.M)
        if first is None:
            raise ValueError(f"No verses for {book}")
        if body[:first.start()].strip():
            yield f"{book}/preface", body[:first.start()].strip()
        for verse, paragraph in sections(body, pattern):
            yield f"{book}/{verse}", paragraph.split(" ", 1)[1].strip()


def ud_treebank_records(data):
    """Extract indexed witness sentences and their published annotations from CoNLL-U."""
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith(".conllu"):
                continue
            content = archive.read(name).decode("utf-8").strip()
            for block in re.split(r"\n[ \t]*\n+", content):
                comments = dict(line[1:].strip().split(" = ", 1) for line in block.splitlines()
                                if line.startswith("#") and " = " in line)
                try:
                    locator = comments.pop("sent_id")
                    text = comments.pop("text")
                except KeyError as error:
                    raise ValueError(f"Missing sentence ID or text in {name}") from error
                yield locator, text, name, comments


def parse(source, data):
    kind = source["parser"]
    if kind == "web":
        text = data.decode("utf-8-sig")
        for line in text.splitlines():
            if line.strip():
                book, verse, content = line.split(" ", 2)
                yield f"{book}/{verse}", content
    elif kind == "tanzil":
        for line in data.decode("utf-8").splitlines():
            if line and not line.startswith("#"):
                sura, aya, content = line.split("|", 2)
                yield f"{sura}:{aya}", content
    elif kind == "oshb":
        ns = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            for member in archive:
                if not member.name.endswith(".xml") or member.name.endswith("VerseMap.xml"):
                    continue
                root = ET.fromstring(archive.extractfile(member).read())
                for verse in root.findall(".//o:verse", ns):
                    elements = [child for child in verse if child.tag != f"{{{ns['o']}}}note"]
                    yield verse.attrib["osisID"], " ".join(
                        "".join(element.itertext()) for element in elements)
    elif kind == "bilara":
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for name in archive.namelist():
                if name.endswith(".json"):
                    yield from json.loads(archive.read(name)).items()
    elif kind in {"perseus-hymns", "perseus-lines"}:
        ns = {"t": "http://www.tei-c.org/ns/1.0"}
        tags = {f"{{{ns['t']}}}note", f"{{{ns['t']}}}stage"}

        def reading(element):
            text = element.text or ""
            for child in element:
                if child.tag not in tags:
                    text += reading(child)
                text += child.tail or ""
            return text

        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for name in sorted(archive.namelist()):
                if name.endswith(".xml"):
                    root = ET.fromstring(archive.read(name))
                    lines = root.findall(".//t:body//t:l", ns)
                    if kind == "perseus-lines":
                        for line in lines:
                            yield line.attrib["n"], " ".join(reading(line).split())
                    else:
                        yield str(int(name[3:6])), "\n".join(" ".join(reading(line).split()) for line in lines)
    elif kind == "coptic-thomas":
        ns = {"t": "http://www.tei-c.org/ns/1.0"}
        root = ET.fromstring(data)
        divisions = root.findall("./t:text/t:body/t:div1", ns)
        expected = [str(n) for n in range(115)] + ["subtitle"]
        if [division.get("n") for division in divisions] != expected:
            raise ValueError("Gospel of Thomas division sequence differs from the witness")
        for division in divisions:
            reflowed = []
            for paragraph in division.findall("t:p", ns):
                phrases = [
                    "".join("".join("".join(word.itertext()).split()) for word in phrase.findall("t:w", ns))
                    for phrase in paragraph.findall(".//t:phr", ns)
                ]
                reflowed.append(" ".join(filter(None, phrases)))
            yield division.attrib["n"], "\n".join(filter(None, reflowed))
    elif kind == "ud-treebank":
        for locator, text, _, _ in ud_treebank_records(data):
            yield locator, text
    elif kind == "avestan-ud":
        field = "translation" if source["language"] == "en" else "text"
        for block in data.decode("utf-8").strip().split("\n\n"):
            metadata = dict(line[2:].split(" = ", 1) for line in block.splitlines()
                            if line.startswith("# ") and " = " in line)
            if metadata.get("sent_id") and metadata.get(field):
                yield metadata["sent_id"], metadata[field]
            else:
                raise ValueError(f"Missing Avestan treebank sentence ID or {field}")
    elif kind == "archive-ocr":
        lines = data.decode("utf-8").splitlines(keepends=True)
        for start in range(0, len(lines), 140):
            end = min(start + 140, len(lines))
            text = "".join(lines[start:end]).strip()
            if text:
                yield f"OCR-lines/{start+1}-{end}", text
    elif kind == "selection":
        for unit in json.loads(data):
            yield unit["locator"], unit["text"]
    else:
        text = gutenberg(data)
        if kind == "mormon":
            yield from mormon(text)
        elif kind == "apocrypha":
            yield from apocrypha(text)
        elif kind == "dhammapada":
            text = text[text.index("Chapter I. The Twin-Verses"):]
            for _, paragraph in paragraphs(text):
                match = re.match(r"(\d+(?:, \d+)?)\.\s+(.*)", paragraph, re.S)
                if match:
                    yield match[1].replace(", ", "-"), match[2]
        elif kind == "diamond-gemmell":
            yield from sections(text, r"^\[Chapter (\d+(?: and \d+)?)\]$", "\n                               INDEX")
        elif kind == "lotus-soothill":
            yield from sections(text, r"^ {30,}([IVXLCDM]+)$", "\n                                GLOSSARY")
        elif kind == "eddas-bellows":
            table = text.split("CONTENTS [1]", 1)[1].split("\nNOTE", 1)[0]
            titles = re.findall(r"^ {8}(.+?) {2,}\d+$", table, re.M)
            headings = "|".join(re.escape(title.upper()) for title in titles)
            yield from sections(text, rf"^({headings})$", "\nPRONOUNCING INDEX OF PROPER NAMES")
        elif kind == "gita":
            yield from sections(text, r"^\s*CHAPTER ([IVXLCDM]+)[ \t]*$")
        elif kind == "zhuangzi":
            yield from sections(text, r"^CHAPTER ([IVXLCDM]+)\.$", "\n_INDEX_")
        elif kind == "analects":
            yield from sections(text, r"^BOOK ([IVXLCDM]+)\.")
        elif kind == "homeric":
            text = text.split("\nTHE HOMERIC HYMNS\n", 1)[1]
            yield from sections(text, r"^([IVXLCDM]+)\. TO ", "\nHOMER’S EPIGRAMS")
        elif kind == "upanishads":
            pattern = r"^ *(Isa-Upanishad|Katha-Upanishad|KENA-UPANISHAD) *$"
            works = {}
            for name, body in sections(text, pattern):
                works[name] = body
            for name, body in works.items():
                yield from paragraphs(body, name.lower() + "/p")
        elif kind in {"tao", "edda", "egyptian", "rodwell"}:
            yield from paragraphs(text)
        else:
            raise ValueError(f"Unknown parser {kind}")
