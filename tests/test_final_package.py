import errno
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from scripts.package_final import W, package


class FinalPackageTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.output = self.directory / "终稿.zip"

    def document(self, name, markup=""):
        path = self.directory / name
        with ZipFile(path, "w") as doc:
            doc.writestr("word/document.xml", f'<w:document xmlns:w="{W[1:-1]}"><w:body>'
                         f'<w:p><w:r><w:t>正文</w:t></w:r></w:p>{markup}</w:body></w:document>')
        return path

    def test_returns_selected_originals_and_protects_existing_output(self):
        document = self.document("说明书.docx")
        package(self.output, [document])
        with ZipFile(self.output) as archive:
            self.assertEqual(archive.namelist(), [document.name])
            self.assertEqual(archive.read(document.name), document.read_bytes())
        original = self.output.read_bytes()
        with self.assertRaises(FileExistsError):
            package(self.output, [document])
        self.assertEqual(original, self.output.read_bytes())

    def test_never_publishes_partial_or_tracked_package(self):
        for tag in ("ins", "commentReference", "rPrChange"):
            with self.subTest(tag=tag):
                documents = [self.document("权利要求书.docx"), self.document("说明书.docx", f"<w:{tag}/>")]
                with self.assertRaises(ValueError):
                    package(self.output, documents)
                self.assertFalse(self.output.exists())

    def test_plain_text_does_not_satisfy_native_equation_request(self):
        document = self.document("说明书.docx")
        with self.assertRaisesRegex(ValueError, "native Word equation"):
            package(self.output, [document], [document.name])
        self.assertFalse(self.output.exists())
        document = self.document("说明书.docx", '<w:p><m:oMath xmlns:m='
                                 '"http://schemas.openxmlformats.org/officeDocument/2006/math">'
                                 '<m:r><m:t>L</m:t></m:r></m:oMath></w:p>')
        package(self.output, [document], [document.name])
        self.assertTrue(self.output.exists())

    def test_rejects_corrupt_internal_xml(self):
        document = self.document("摘要.docx")
        with ZipFile(document, "a") as doc:
            doc.writestr("word/footer1.xml", "<broken")
        with self.assertRaises(ET.ParseError):
            package(self.output, [document])
        self.assertFalse(self.output.exists())

    def test_fallback_publishes_without_overwriting(self):
        path = self.document("说明书.docx")
        with patch("scripts.package_final.os.link", side_effect=OSError(errno.ENOTSUP, "no links")):
            package(self.output, [path])
            with ZipFile(self.output) as bundle:
                self.assertEqual(bundle.read(path.name), path.read_bytes())
            self.output.write_bytes(b"existing")
            with self.assertRaises(FileExistsError):
                package(self.output, [path])
            self.assertEqual(self.output.read_bytes(), b"existing")

    def test_both_metadata_identities_require_explicit_retention(self):
        path = self.document("说明书.docx")
        with ZipFile(path, "a") as doc:
            doc.writestr("docProps/core.xml", '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/'
                         'package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/">'
                         '<dc:creator>甲</dc:creator><cp:lastModifiedBy>乙</cp:lastModifiedBy></cp:coreProperties>')
        for allowed, field in [([], "creator"), (["甲"], "lastModifiedBy")]:
            with self.assertRaisesRegex(ValueError, field):
                package(self.output, [path], allowed_authors=allowed)
            self.assertFalse(self.output.exists())
        package(self.output, [path], allowed_authors=["甲", "乙"])
        self.assertTrue(self.output.exists())
