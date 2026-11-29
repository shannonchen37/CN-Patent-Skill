"""Build an explicitly selected clean DOCX delivery ZIP after content review."""
import argparse
import os
import shutil
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
HISTORY = {
    "ins", "del", "moveFrom", "moveTo", "cellIns", "cellDel", "cellMerge",
    "commentRangeStart", "commentRangeEnd", "commentReference",
    "moveFromRangeStart", "moveFromRangeEnd", "moveToRangeStart", "moveToRangeEnd",
}


def verify_docx(data, filename, require_equation=False):
    """Check common delivery defects; meaning, highlights and layout need review."""
    with ZipFile(data) as doc:
        bad_member = doc.testzip()
        if bad_member:
            raise ValueError(f"{filename}: damaged member {bad_member}")
        body = ET.fromstring(doc.read("word/document.xml"))
        if require_equation and body.find(
            ".//{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath"
        ) is None:
            raise ValueError(f"{filename}: expected a native Word equation in the main document")
        if not any((n.text or "").strip() for n in body.iter(W + "t")) and not any(
            n.tag in {W + "drawing", W + "pict", W + "object"} for n in body.iter()
        ):
            raise ValueError(f"{filename}: empty main document")
        for part in doc.namelist():
            if not (part.startswith("word/") and part.endswith(".xml")):
                continue
            root = body if part == "word/document.xml" else ET.fromstring(doc.read(part))
            for node in root.iter():
                if not node.tag.startswith(W):
                    continue
                name = node.tag[len(W):]
                if name == "comment" or name in HISTORY or name.endswith("PrChange") or name in {
                    "tblGridChange", "numberingChange",
                }:
                    raise ValueError(f"{filename}: review markup {name} in {part}")


def package(output, documents, equations_in=()):
    if output.suffix.lower() != ".zip":
        raise ValueError("Use a new .zip output file")
    if any(p.suffix.lower() != ".docx" for p in documents):
        raise ValueError("Select only final .docx files")
    if not documents or len({p.name.casefold() for p in documents}) != len(documents):
        raise ValueError("Select files with distinct delivery names")
    if set(equations_in) - {p.name for p in documents}:
        raise ValueError("--equations-in must name a selected DOCX file by its delivery name")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        draft = Path(tmp) / "package.zip"
        with ZipFile(draft, "w", ZIP_DEFLATED) as bundle:
            for document in documents:
                bundle.write(document, document.name)
        with ZipFile(draft) as bundle:
            for filename in bundle.namelist():
                # Inspect the bytes in the outgoing archive, including after a source edit.
                with bundle.open(filename) as source, tempfile.TemporaryFile() as copy:
                    shutil.copyfileobj(source, copy)
                    copy.seek(0)
                    verify_docx(copy, filename, filename in equations_in)
        # Publish the exact verified archive atomically, without replacing a hand-edited file.
        os.link(draft, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("documents", nargs="+", type=Path)
    parser.add_argument("--equations-in", action="append", default=[], metavar="FILENAME",
                        help="expect native Word math in this selected document (repeatable)")
    args = parser.parse_args()
    try:
        package(args.output, args.documents, args.equations_in)
    except (OSError, BadZipFile, KeyError, RuntimeError, ValueError, ET.ParseError) as exc:
        parser.exit(1, f"Package check failed: {exc}\n")


if __name__ == "__main__":
    main()
