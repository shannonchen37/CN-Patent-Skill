import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.review_docx import W, W14, W15, inspect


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

    def test_shading_inherited_highlight_and_threaded_comments(self):
        namespaces = f'xmlns:w="{W[1:-1]}" xmlns:w14="{W14[1:-1]}" xmlns:w15="{W15[1:-1]}"'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "marked.docx"
            with ZipFile(path, "w") as doc:
                doc.writestr("word/styles.xml", f'''<w:styles {namespaces}>
                  <w:style w:type="character" w:styleId="mark"><w:rPr><w:highlight w:val="yellow"/>
                  </w:rPr></w:style><w:style w:styleId="child" w:type="character">
                  <w:basedOn w:val="mark"/></w:style></w:styles>''')
                doc.writestr("word/document.xml", f'''<w:document {namespaces}><w:body><w:p>
                  <w:pPr><w:shd w:fill="FFFF00" w:val="clear"/></w:pPr>
                  <w:r><w:rPr><w:rStyle w:val="child"/><w:shd w:fill="FF0000" w:val="clear"/>
                  </w:rPr><w:t>标色</w:t></w:r><w:r><w:rPr><w:rStyle w:val="child"/>
                  <w:highlight w:val="none"/></w:rPr><w:t>覆盖</w:t></w:r>
                  <w:ins w:id="44" w:author="乙" w:date="2026-01-01T00:00:00Z">
                  <w:r><w:t>新增</w:t></w:r></w:ins></w:p></w:body></w:document>''')
                doc.writestr("word/comments.xml", f'''<w:comments {namespaces}>
                  <w:comment w:id="2"><w:p><w:r><w:t>甲</w:t></w:r></w:p>
                  <w:p w14:paraId="AB"><w:r><w:t>乙</w:t></w:r></w:p></w:comment>
                  <w:comment w:id="3"><w:p w14:paraId="CD"><w:r><w:t>答</w:t></w:r>
                  </w:p></w:comment></w:comments>''')
                doc.writestr("word/commentsExtended.xml", f'''<w15:commentsEx {namespaces}>
                  <w15:commentEx w15:paraId="AB" w15:done="1"/>
                  <w15:commentEx w15:paraId="CD" w15:paraIdParent="AB"/></w15:commentsEx>''')
            result = inspect(path)
            first, reply = result["comments"]
            self.assertEqual(first["text"], "甲\n乙")
            self.assertTrue(first["resolved"])
            self.assertFalse(reply["resolved"])
            self.assertEqual(reply["parentId"], "2")
            inherited, override, insertion = result["paragraphs"][0]["marks"]
            self.assertEqual(inherited["highlight"], "yellow")
            self.assertEqual(inherited["shading"]["fill"], "FF0000")
            self.assertEqual(override["highlight"], "none")
            self.assertEqual(override["paragraphShading"]["fill"], "FFFF00")
            self.assertEqual(insertion["date"], "2026-01-01T00:00:00Z")

    def test_paragraph_break_changes_without_text_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "breaks.docx"
            with ZipFile(path, "w") as doc:
                doc.writestr("word/document.xml", f'''<w:document xmlns:w="{W[1:-1]}"><w:body>
                  <w:p><w:pPr><w:rPr><w:del w:id="4" w:author="甲"/></w:rPr></w:pPr>
                  <w:r><w:t>前段</w:t></w:r></w:p>
                  <w:p><w:pPr><w:rPr><w:ins w:id="5" w:author="乙" w:date="2026-01-02T00:00:00Z"/>
                  </w:rPr></w:pPr></w:p><w:p><w:r><w:t>后段</w:t></w:r></w:p>
                  </w:body></w:document>''')
            records = inspect(path)["paragraphs"]
            self.assertEqual([(p["number"], p["context"]) for p in records], [(1, "前段"), (2, "")])
            deletion, insertion = [p["marks"][0] for p in records]
            self.assertEqual(deletion, dict(kind="paragraphMark", revision="del", id="4", author="甲"))
            self.assertEqual(insertion, dict(kind="paragraphMark", revision="ins", id="5", author="乙",
                                             date="2026-01-02T00:00:00Z"))
