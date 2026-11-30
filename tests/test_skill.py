import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SkillPackageTest(unittest.TestCase):
    def test_local_links_resolve_in_installed_tree(self):
        pages = [ROOT / "SKILL.md", ROOT / "README.md", *(ROOT / "references").glob("*.md")]
        for page in pages:
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", page.read_text()):
                if "://" not in target:
                    with self.subTest(page=page.name, target=target):
                        filename, _, anchor = target.partition("#")
                        destination = page.parent / filename if filename else page
                        self.assertTrue(destination.is_file())
                        if anchor:
                            headings = re.findall(r"^#{1,6} +(.+)$", destination.read_text(), re.MULTILINE)
                            # Current linked headings use Chinese characters and plain words.
                            slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                            self.assertIn(anchor, slugs)

    def test_installation_name_agrees_with_agent_prompt(self):
        name = re.search(r"^name: (.+)$", (ROOT / "SKILL.md").read_text(), re.MULTILINE)[1]
        self.assertEqual(name, "cn-patent-skill")
        self.assertIn(f"${name}", (ROOT / "agents/openai.yaml").read_text())
        self.assertIn(f"skills/{name}", (ROOT / "README.md").read_text())
