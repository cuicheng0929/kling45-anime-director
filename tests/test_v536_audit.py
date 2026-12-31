"""Guard the v5.4.0 one-pass audit: topic scope parity, hit-stop numbers, decelerator separation."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
REFS = ROOT / "references"


class TestV536OnePassAudit(unittest.TestCase):
    def test_version_and_release_notes(self):
        self.assertIn('version: "5.4.4"', ENTRY)
        self.assertIn("- **v5.4.4（", README)
        self.assertIn("公开版（v5.4.4）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)

    def test_fasang_allowed_topics_identical_across_pages(self):
        series = (REFS / "series-consistency.md").read_text(encoding="utf-8")
        fluid = (REFS / "fx-fluid-anchor.md").read_text(encoding="utf-8")
        topics = ["仙侠", "玄幻", "修真", "魔幻", "西幻", "都市异能"]
        for t in topics:
            self.assertIn(t, series)
            self.assertIn(t, fluid)
        for page in (series, fluid):
            self.assertIn("都市日常段不挂", page)
            self.assertIn("纯都市与现实题材不默认挂", page)
            self.assertIn("说明与写实感的冲突", page)
            self.assertIn("允许／禁止／显式按委托允许", page)

    def test_hammer_frame_and_hit_stop_grades_agree(self):
        craft = (REFS / "combat-craft.md").read_text(encoding="utf-8")
        row = next(l for l in craft.splitlines() if l.startswith("| ③ 锤帧 |"))
        for token in ("轻击约 0.1 秒", "重击 0.15–0.2 秒", "大招 0.25 秒以上", "顿帧三级"):
            self.assertIn(token, row)
        self.assertNotIn("0.1–0.3 秒", row)

    def test_stagnation_quota_separated_from_decelerator_quota(self):
        for name in ("combat-camera-library.md", "highspeed-combat.md"):
            text = (REFS / name).read_text(encoding="utf-8")
            line = next(l for l in text.splitlines() if "凝滞全场最多两处" in l)
            self.assertIn("顿帧", line, name)
            self.assertIn("减速器配额", line, name)
            self.assertIn("分开算", line, name)
            self.assertIn("不占独立慢镜／定格镜次数", line, name)

    def test_shared_version_marker(self):
        versions = set()
        for p in (ROOT / "tests").glob("test_*.py"):
            versions.update(re.findall(r'version: "([0-9.]+)"', p.read_text(encoding="utf-8")))
        self.assertEqual(versions, {"5.4.4"}, versions)


if __name__ == "__main__":
    unittest.main()
