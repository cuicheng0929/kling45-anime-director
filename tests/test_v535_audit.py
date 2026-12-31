"""Guard the v5.4.0 convergence audit: field contracts, examples, test parity, rule polarity."""

import glob
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
REFS = ROOT / "references"


def _md():
    return sorted(ROOT.glob("**/*.md"))


class TestV535ConvergenceAudit(unittest.TestCase):
    def test_version_and_release_notes(self):
        self.assertIn('version: "5.4.4"', ENTRY)
        self.assertIn("- **v5.4.4（", README)
        self.assertIn("公开版（v5.4.4）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)

    def test_fasang_topic_policy_consistent_across_pages(self):
        series = (REFS / "series-consistency.md").read_text(encoding="utf-8")
        fluid = (REFS / "fx-fluid-anchor.md").read_text(encoding="utf-8")
        self.assertNotIn("纯都市与现实题材不出现巨型法相", series)
        self.assertNotIn("纯都市与现实题材不挂巨型法相", fluid)
        self.assertIn("用户明确要求时也可按委托保留", series)
        self.assertIn("用户明确要也照办并说明与写实感的冲突", fluid)
        self.assertIn("用户明确要巨型法相的现实题材也可按委托", series)
        self.assertIn("说明与写实感的冲突", series)
        self.assertIn("说明与写实感的冲突", fluid)

    def test_documented_output_fields_exist_in_scripts(self):
        code = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "scripts").glob("*.py"))
        fields = set()
        for p in _md():
            for m in re.finditer(r"`([a-z][a-z0-9_.]{2,40})`", p.read_text(encoding="utf-8")):
                k = m.group(1)
                if re.match(r"^(lint|stats)\.", k) or k in ("body_sha256", "timing_unmatched"):
                    fields.add(k)
        self.assertGreaterEqual(len(fields), 10)
        for k in fields:
            leaf = k.split(".")[-1]
            self.assertTrue(f'"{leaf}"' in code or f"'{leaf}'" in code, k)

    def test_example_blocks_obey_no_bgm_no_subtitle_policy(self):
        for p in sorted(list(REFS.glob("*example*.md")) + list((ROOT / "evals").glob("*.md"))):
            for block in re.findall(r"```(?:text|json)\s*\n(.*?)\n```", p.read_text(encoding="utf-8"), re.S):
                if len(block) < 200:
                    continue
                for m in re.finditer(r"(?:BGM|背景音乐|配乐|字幕|8K|60\s*帧|0\.3\s*倍慢放)", block):
                    ctx = block[max(0, m.start() - 12):m.end() + 12]
                    self.assertRegex(ctx, r"无|不配|禁|不出现|不含", f"{p.name}: {ctx}")

    def test_tests_share_single_version_and_count(self):
        versions, counts = set(), set()
        for p in (ROOT / "tests").glob("*.py"):
            s = p.read_text(encoding="utf-8")
            versions.update(re.findall(r'version: "([0-9.]+)"', s))
            counts.update(re.findall(r"assertEqual\(len\((?:refs|list\([^)]*glob\([^)]*\)\))\), (\d+)\)", s))
        self.assertEqual(versions, {"5.4.4"}, versions)
        self.assertEqual(counts, {"69"}, counts)

    def test_eval_commands_reference_existing_scripts(self):
        docs = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "evals").glob("*.md"))
        for name in set(re.findall(r"scripts/([a-z_]+\.py)", docs)):
            self.assertTrue((ROOT / "scripts" / name).is_file(), name)

    def test_no_absolute_ban_survives_in_boundary_table_rows(self):
        # For any boundary row allowing explicit-user override, the same page body
        # must not carry an unconditional ban on the same named practice.
        for p in sorted(REFS.glob("*.md")):
            lines = p.read_text(encoding="utf-8").splitlines()
            idx = [i for i, l in enumerate(lines) if l.startswith("## ") and "让行" in l]
            if not idx:
                continue
            body = "\n".join(lines[:idx[-1]])
            for l in lines[idx[-1]:]:
                if not l.startswith("|") or not re.search(r"按委托|用户明确要|也可|照办", l):
                    continue
                cols = [c.strip() for c in l.strip("|").split("|")]
                if len(cols) < 3:
                    continue
                key = cols[0].strip("`")
                terms = [t for t in re.findall(r"[一-龥]{3,6}|[A-Za-z]{4,}", key)]
                for bl in body.splitlines():
                    if any(t in bl for t in terms) and re.search(r"不出现|一律不|绝不", bl):
                        self.assertIn("按委托", bl, f"{p.name}: {bl.strip()[:120]}")

    def test_skill_description_and_entry_route_agree(self):
        desc = ENTRY.split("description: >-", 1)[1].split("metadata:", 1)[0]
        for m in ["HappyHorse", "Agnes", "Seedance", "高速连续攻防", "导演范式", "负面约束词库",
                  "参考视频反析", "空间路线图", "展示型战斗与载体几何", "连载一致性与多人调度"]:
            self.assertIn(m, desc)
            self.assertIn(m, ENTRY)


if __name__ == "__main__":
    unittest.main()
