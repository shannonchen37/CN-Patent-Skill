import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.review_docx import W, inspect


class ReviewTest(unittest.TestCase):
    def test_retains_attribution_and_separates_history_from_current_text(self):
        ns = W[1:-1]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "reply.docx"
            with ZipFile(path, "w") as doc:
                doc.writestr("word/document.xml", f'''<w:document xmlns:w="{ns}"><w:body>
                  <w:tbl><w:tr><w:tc><w:p><w:commentRangeStart w:id="2"/>
                  <w:r><w:t>基线</w:t></w:r><w:del w:author="甲"><w:r><w:delText>旧</w:delText></w:r></w:del>
                  <w:ins w:author="乙"><w:r><w:rPr><w:highlight w:val="yellow"/></w:rPr><w:t>哪步？</w:t></w:r></w:ins>
                  </w:p><w:p><w:commentRangeEnd w:id="2"/><w:r><w:commentReference w:id="2"/></w:r></w:p>
                  </w:tc></w:tr></w:tbl></w:body></w:document>''')
                doc.writestr("word/comments.xml", f'''<w:comments xmlns:w="{ns}">
                  <w:comment w:id="2" w:author="丙"><w:p><w:r><w:t>核对</w:t></w:r></w:p></w:comment>
                  </w:comments>''')
            original = path.read_bytes()
            result = inspect(path)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(result["comments"], [dict(id="2", author="丙", text="核对", paragraphs=[1, 2])])
            paragraph = result["paragraphs"][0]
            self.assertEqual(paragraph["context"], "基线哪步？")
            self.assertIn(dict(text="哪步？", revision="ins", author="乙", highlight="yellow"), paragraph["marks"])
            self.assertIn(dict(text="旧", revision="del", author="甲", highlight=None), paragraph["marks"])
