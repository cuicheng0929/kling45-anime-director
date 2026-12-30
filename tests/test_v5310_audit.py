"""Guard the v5.4.0 one-shot audit: trigger routing, structure, prefix integrity."""

import collections
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "references"
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")


class TestV5310OneShotAudit(unittest.TestCase):
    def test_version_and_counts(self):
        self.assertIn('version: "5.4.3"', ENTRY)
        self.assertIn("- **v5.4.3（", README)
        self.assertIn("公开版（v5.4.3）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)
        versions = set()
        for p in (ROOT / "tests").glob("test_*.py"):
            versions.update(re.findall(r'version: "([0-9.]+)"', p.read_text(encoding="utf-8")))
        self.assertEqual(versions, {"5.4.3"}, versions)

    def test_high_energy_trigger_no_self_contradiction(self):
        txt = (REFS / "beat-state-contract.md").read_text(encoding="utf-8")
        self.assertIn("“高速运镜、环绕、快推快拉、子弹时间、快切、同场合击”任一项", txt)
        self.assertIn("只提前六项中的一两个术语时只写映射", txt)
        self.assertIn("“持续高燃／爆点密集”本身既触发映射", txt)
        self.assertIn("“持续高燃／爆点密集”同时触发两者", txt)
        self.assertNotIn("子弹时间、快切、同场合击、爆点密集”任一项", txt)

    def test_numbered_headings_continuous(self):
        cn = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6,
              "七": 7, "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12,
              "十三": 13, "十四": 14, "十五": 15, "十六": 16}
        for p in ROOT.rglob("*.md"):
            nums = []
            for line in p.read_text(encoding="utf-8").splitlines():
                m = re.match(r"^##\s+([一二三四五六七八九十]+)、", line)
                if m:
                    nums.append(cn.get(m.group(1)))
            if len(nums) >= 3:
                self.assertEqual(nums, list(range(1, len(nums) + 1)), p.name)

    def test_named_checklists_have_unique_titles(self):
        titles = []
        for p in ROOT.rglob("*.md"):
            for line in p.read_text(encoding="utf-8").splitlines():
                m = re.match(r"^#{1,4}\s+(.*?(?:五问|三问|四问|六问|七问|自问|自查|清单|铁律|原则|检查表))", line)
                if m:
                    titles.append(m.group(1))
        dup = [k for k, v in collections.Counter(titles).items() if v > 1]
        self.assertEqual(dup, [])

    def test_markdown_integrity(self):
        for p in ROOT.rglob("*.md"):
            lines = p.read_text(encoding="utf-8").splitlines()
            fence = False
            for i, line in enumerate(lines, 1):
                if line.startswith("```"):
                    fence = not fence
                    continue
                if fence:
                    continue
                self.assertFalse(re.search(r"\[[^\]]*\]\([^)]*$", line), f"{p.name}:{i}")
            self.assertFalse(fence, p.name)

    def test_mj_prefix_examples_use_canonical_text(self):
        canon = dict(re.findall(
            r"(?m)^### (A|A-en)\n\n```text\n([^\n]+)\n```$",
            (REFS / "mj-style-lock.md").read_text(encoding="utf-8")))
        self.assertEqual(set(canon), {"A", "A-en"})
        examples = [m.group(0) for m in re.finditer(
            r"(?m)^高规格日本剧场版2D手绘动画正片质感[^\n]*",
            (REFS / "anime-style-fusion-matrix.md").read_text(encoding="utf-8"))]
        self.assertEqual(len(examples), 2)
        for line in examples:
            self.assertTrue(line.startswith(canon["A"]))
        with tempfile.TemporaryDirectory() as d:
            for i, line in enumerate(examples, 1):
                f = Path(d) / f"f{i}.txt"
                f.write_text(line, encoding="utf-8")
                r = subprocess.run(
                    [sys.executable, "-B", str(ROOT / "scripts/check_mj_first_frame.py"),
                     str(f), "--mj-style", "A"], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, (i, r.stdout + r.stderr))


if __name__ == "__main__":
    unittest.main()
