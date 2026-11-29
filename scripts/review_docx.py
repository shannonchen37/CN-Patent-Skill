"""Index review markings in the main body of a Word DOCX without modifying it."""
import argparse
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def text_of(element):
    return "".join(n.text or "" for n in element.iter()
                   if n.tag in (W + "t", W + "delText"))


def inspect(path):
    with ZipFile(path) as archive:
        body = ET.fromstring(archive.read("word/document.xml"))
        comments = {}
        if "word/comments.xml" in archive.namelist():
            for comment in ET.fromstring(archive.read("word/comments.xml")).findall(W + "comment"):
                key = comment.get(W + "id")
                comments[key] = dict(id=key, author=comment.get(W + "author"),
                                     text=text_of(comment), paragraphs=[])

    paragraphs = []
    for number, paragraph in enumerate(body.iter(W + "p"), 1):
        marks = []
        context = []

        def visit(node, revision=None, author=None):
            if node is not paragraph and node.tag == W + "p":
                return  # Text-box paragraphs are visited separately.
            if node.tag in (W + "commentRangeStart", W + "commentRangeEnd", W + "commentReference"):
                key = node.get(W + "id")
                comment = comments.setdefault(key, dict(id=key, author=None, text=None, paragraphs=[]))
                if number not in comment["paragraphs"]:
                    comment["paragraphs"].append(number)
                marks.append(dict(kind="commentAnchor", id=key))
            if node.tag in (W + "ins", W + "del", W + "moveFrom", W + "moveTo"):
                revision = node.tag[len(W):]
                author = node.get(W + "author")
            if node.tag == W + "r":
                value = "".join(child.text or "" for child in node
                                if child.tag in (W + "t", W + "delText"))
                if revision not in ("del", "moveFrom"):
                    context.append(value)
                highlight = node.find(W + "rPr/" + W + "highlight")
                color = highlight.get(W + "val") if highlight is not None else None
                if value and (revision or color not in (None, "none")):
                    marks.append(dict(text=value, revision=revision, author=author, highlight=color))
            for child in node:
                visit(child, revision, author)

        visit(paragraph)
        if marks:
            paragraphs.append(dict(number=number, context="".join(context), marks=marks))
    return dict(file=str(path), comments=list(comments.values()), paragraphs=paragraphs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("documents", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        results = [inspect(path) for path in args.documents]
    except (BadZipFile, KeyError, OSError, ET.ParseError, RuntimeError) as exc:
        parser.exit(1, f"DOCX read error: {exc}\n")
    json.dump(results, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
