"""Guard the v5.4.0 one-shot audit: fix propagation, count claims, routing coverage."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "references"
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")


class TestV5311OneShotAudit(unittest.TestCase):
    def test_version_and_counts(self):
        self.assertIn('version: "5.4.4"', ENTRY)
        self.assertIn("- **v5.4.4（", README)
        self.assertIn("公开版（v5.4.4）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)
        versions = set()
        for p in (ROOT / "tests").glob("test_*.py"):
            versions.update(re.findall(r'version: "([0-9.]+)"', p.read_text(encoding="utf-8")))
        self.assertEqual(versions, {"5.4.4"}, versions)

    def test_route_map_propagates_on_screen_text_exemption(self):
        txt = (REFS / "route-map.md").read_text(encoding="utf-8")
        self.assertIn("用户明确要求成片带字时按[画面标记](series-consistency.md#九边界让行连载)与委托保留", txt)
        self.assertNotIn("| 标注不入成片 | 画面标记按题材 | 标记写在分镜或后期说明，不进生成正文 |", txt)
        series = (REFS / "series-consistency.md").read_text(encoding="utf-8")
        negative = (REFS / "negative-constraints.md").read_text(encoding="utf-8")
        for body in (txt, series, negative):
            self.assertIn("用户明确", body)
            self.assertIn("路线图、标注图", body)

    def test_high_energy_mapping_count_no_stale_seven(self):
        txt = (REFS / "beat-state-contract.md").read_text(encoding="utf-8")
        self.assertNotIn("高燃映射七项", txt)
        self.assertIn("高燃映射（前六项术语＋持续高燃／爆点密集）", txt)
        self.assertIn("只提前六项中的一两个术语时只写映射", txt)

    def test_readme_four_work_paths_match_table(self):
        row = next(l for l in README.splitlines() if "四条工作路径与首帧多格拼图参考法" in l)
        self.assertIn("纯文生", row)
        self.assertIn("单首帧", row)
        self.assertIn("首尾双帧", row)
        self.assertIn("先选案再出配套首帧", row)
        inp = (REFS / "input-and-delivery.md").read_text(encoding="utf-8")
        section = inp.split("## 四条工作路径", 1)[1].split("**首帧交付。**", 1)[0]
        table_rows = [l for l in section.splitlines() if l.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", l)]
        self.assertEqual(len(table_rows) - 1, 4)

    def test_wan3_routing_and_boundary_coverage(self):
        self.assertIn("HappyHorse、Wan 3.0 适配规则", ENTRY)
        self.assertIn("Wan 3.0 多模态与首尾帧按通用母版和保守回退", ENTRY)
        adapters = (REFS / "model-adapters.md").read_text(encoding="utf-8")
        self.assertIn("- **Wan 3.0**", adapters)
        self.assertIn("| Wan 3.0 能力清单 |", adapters)
        evals = (ROOT / "evals/README.md").read_text(encoding="utf-8")
        self.assertIn("HappyHorse 1.0、Wan 3.0", evals)

    def test_all_references_reachable_from_entry(self):
        LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

        def links_of(p):
            out = set()
            for m in LINK.finditer(p.read_text(encoding="utf-8")):
                t = m.group(1).split("#")[0]
                if not t or t.startswith("http"):
                    continue
                q = (p.parent / t).resolve()
                if q.is_file() and q.suffix == ".md":
                    out.add(q)
            return out

        seen = {(ROOT / "SKILL.md").resolve()}
        stack = list(seen)
        while stack:
            for q in links_of(stack.pop()):
                if q not in seen:
                    seen.add(q)
                    stack.append(q)
        unreachable = sorted(p.name for p in REFS.glob("*.md") if p.resolve() not in seen)
        self.assertEqual(unreachable, [])

    def test_no_stale_fix_phrasings_and_valid_json_blocks(self):
        stale = ["HappyWan", "现实题材不出现", "0.1–0.3 秒凝滞",
                 "高燃映射七项", "| 标注不入成片 | 画面标记按题材 | 标记写在分镜或后期说明，不进生成正文 |"]
        for p in ROOT.rglob("*.md"):
            if p.name in ("README.md", "SOURCE.md"):
                continue
            txt = p.read_text(encoding="utf-8")
            for s in stale:
                self.assertNotIn(s, txt, (p.name, s))
            for block in re.findall(r"```json\s*\n(.*?)\n```", txt, re.S):
                json.loads(block)


if __name__ == "__main__":
    unittest.main()
