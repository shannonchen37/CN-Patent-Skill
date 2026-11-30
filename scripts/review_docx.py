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


W14 = "{http://schemas.microsoft.com/office/word/2010/wordml}"
W15 = "{http://schemas.microsoft.com/office/word/2012/wordml}"


def read_comments(archive):
    comments = {}
    if "word/comments.xml" not in archive.namelist():
        return comments
    by_last_paragraph = {}
    for comment in ET.fromstring(archive.read("word/comments.xml")).findall(W + "comment"):
        key = comment.get(W + "id")
        parts = list(comment.iter(W + "p"))
        comments[key] = dict(id=key, author=comment.get(W + "author"),
                             text="\n".join(text_of(p) for p in parts), paragraphs=[])
        if parts and parts[-1].get(W14 + "paraId"):
            by_last_paragraph[parts[-1].get(W14 + "paraId").upper()] = key
    if "word/commentsExtended.xml" in archive.namelist():
        for entry in ET.fromstring(archive.read("word/commentsExtended.xml")).findall(W15 + "commentEx"):
            key = by_last_paragraph.get(entry.get(W15 + "paraId", "").upper())
            if key is not None:
                comments[key]["resolved"] = entry.get(W15 + "done", "0").lower() in ("1", "true", "on")
                parent = entry.get(W15 + "paraIdParent")
                if parent:
                    comments[key]["parentId"] = by_last_paragraph.get(parent.upper())
    return comments


def formatting(properties):
    result = {}
    if properties is not None:
        color = properties.find(W + "highlight")
        if color is not None:
            result["highlight"] = color.get(W + "val")
        shade = properties.find(W + "shd")
        if shade is not None:
            result["shading"] = {k.removeprefix(W): v for k, v in shade.attrib.items()}
    return result


def style_chain(styles, name):
    chain = []
    seen = set()
    while name in styles and name not in seen:
        seen.add(name)
        style = styles[name]
        chain.append(style)
        base = style.find(W + "basedOn")
        name = base.get(W + "val") if base is not None else None
    return reversed(chain)


def style_name(element, path, default=None):
    style = element.find(path)
    return style.get(W + "val") if style is not None else default


def inspect(path):
    with ZipFile(path) as archive:
        body = ET.fromstring(archive.read("word/document.xml"))
        comments = read_comments(archive)
        styles_xml = ET.Element("styles")
        if "word/styles.xml" in archive.namelist():
            styles_xml = ET.fromstring(archive.read("word/styles.xml"))
    styles = {s.get(W + "styleId"): s for s in styles_xml.findall(W + "style")}
    defaults = {s.get(W + "type"): key for key, s in styles.items()
                if s.get(W + "default") in ("1", "true", "on")}
    default_run = formatting(styles_xml.find(f"{W}docDefaults/{W}rPrDefault/{W}rPr"))
    default_paragraph = formatting(styles_xml.find(f"{W}docDefaults/{W}pPrDefault/{W}pPr"))
    paragraphs = []
    for number, paragraph in enumerate(body.iter(W + "p"), 1):
        marks = []
        context = []
        for change in paragraph.findall(f"{W}pPr/{W}rPr/*"):
            if change.tag in (W + "ins", W + "del"):
                mark = dict(kind="paragraphMark", revision=change.tag[len(W):])
                for field in ("id", "author", "date"):
                    if W + field in change.attrib:
                        mark[field] = change.get(W + field)
                marks.append(mark)

        base_run = default_run.copy()
        para_format = default_paragraph.copy()
        name = style_name(paragraph, f"{W}pPr/{W}pStyle", defaults.get("paragraph"))
        for style in style_chain(styles, name):
            base_run.update(formatting(style.find(W + "rPr")))
            para_format.update(formatting(style.find(W + "pPr")))
        para_format.update(formatting(paragraph.find(W + "pPr")))

        def visit(node, revision=None, author=None, date=None):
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
                date = node.get(W + "date")
            if node.tag == W + "r":
                value = "".join(child.text or "" for child in node
                                if child.tag in (W + "t", W + "delText"))
                if revision not in ("del", "moveFrom"):
                    context.append(value)
                run_format = base_run.copy()
                name = style_name(node, f"{W}rPr/{W}rStyle", defaults.get("character"))
                for style in style_chain(styles, name):
                    run_format.update(formatting(style.find(W + "rPr")))
                run_format.update(formatting(node.find(W + "rPr")))
                highlight = run_format.get("highlight")
                mark = dict(text=value, revision=revision, author=author, highlight=highlight)
                if date:
                    mark["date"] = date
                for key, props in (("shading", run_format), ("paragraphShading", para_format)):
                    shade = props.get("shading")
                    if shade and shade.get("val") != "nil":
                        mark[key] = shade
                if value and (revision or highlight not in (None, "none")
                              or "shading" in mark or "paragraphShading" in mark):
                    marks.append(mark)
            for child in node:
                visit(child, revision, author, date)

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
