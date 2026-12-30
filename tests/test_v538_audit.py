"""Guard the v5.4.0 behavioral audit: ultimate compression vs transformation stages, group naming."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
REFS = ROOT / "references"


class TestV538BehavioralAudit(unittest.TestCase):
    def test_version_and_release_notes(self):
        self.assertIn('version: "5.4.2"', ENTRY)
        self.assertIn("- **v5.4.2（", README)
        self.assertIn("公开版（v5.4.2）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)

    def test_ultimate_compression_defers_to_transformation_stages(self):
        ult = (REFS / "ultimate-and-settlement.md").read_text(encoding="utf-8")
        show = (REFS / "showcase-and-scale.md").read_text(encoding="utf-8")
        self.assertIn("压到 0.3–0.6 秒", ult)
        self.assertIn("showcase-and-scale.md#六变身巨物与法相", ult)
        self.assertIn("武斗接大招压缩第 3–6 阶段", ult)
        self.assertIn("不压进 0.3–0.6 秒", ult)
        self.assertIn("六阶段，不允许一帧完成", show)
        self.assertIn("ultimate-and-settlement.md#二十阶段结构", show)
        self.assertIn("不含这类显形的武斗接大招", show)

    def test_negative_selection_groups_match_canonical_headings(self):
        neg = (REFS / "negative-constraints.md").read_text(encoding="utf-8")
        headings = set(re.findall(r"(?m)^### 3\.\d+ (.+)$", neg))
        self.assertEqual(len(headings), 8)
        step = next(l for l in neg.splitlines() if l.startswith("3. 从「"))
        named = re.findall(r"「([^」]+)」", step)
        self.assertEqual(len(named), 6)
        for g in named:
            self.assertIn(g, headings, g)
        for legacy in ("身份／武器", "空间连续、摄影", "特效环境里"):
            self.assertNotIn(legacy, neg)

    def test_shared_version_marker(self):
        versions = set()
        for p in (ROOT / "tests").glob("test_*.py"):
            versions.update(re.findall(r'version: "([0-9.]+)"', p.read_text(encoding="utf-8")))
        self.assertEqual(versions, {"5.4.2"}, versions)


if __name__ == "__main__":
    unittest.main()
