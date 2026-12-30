"""Guard the v5.3.3 exhaustive audit: structure, naming, semantics, enumerations, script parity."""

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")


def _md_files():
    return sorted(ROOT.glob("**/*.md"))


def _section(text, start, end=None):
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(end, i) if end else len(text)
    return text[i:j if j > 0 else len(text)]


class TestV533ExhaustiveAudit(unittest.TestCase):
    def test_version_and_release_notes(self):
        self.assertIn('version: "5.4.0"', ENTRY)
        self.assertIn("- **v5.4.0（", README)
        self.assertIn("公开版（v5.4.0）", SOURCE)
        self.assertIn("v5.4.0", SOURCE)
        self.assertEqual(len(list((ROOT / "references").glob("*.md"))), 69)

    def test_four_work_paths_name_unified(self):
        self.assertIn("四条工作路径", ENTRY)
        self.assertIn("四条工作路径与首帧多格拼图参考法", README)
        self.assertIn("## 四条工作路径", (ROOT / "references/input-and-delivery.md").read_text(encoding="utf-8"))
        current = _section(README, "## 核心特性", "## 版本记录")
        self.assertNotIn("四条输入路径", current)
        self.assertNotIn("四条输入路径", ENTRY)
        for p in sorted((ROOT / "references").glob("*.md")):
            self.assertNotIn("四条输入路径", p.read_text(encoding="utf-8"), str(p))

    def test_paradigm_examples_not_closed_list(self):
        seg = _section(ENTRY, "要判断这场戏靠什么让人看下去", "角色 PV")
        self.assertIn("十四个范式家族", seg)
        self.assertIn("例如", seg)
        self.assertIn("等", seg)

    def test_high_energy_map_and_contract_are_separate_switches(self):
        seg = (ROOT / "references/beat-state-contract.md").read_text(encoding="utf-8")
        self.assertIn("两个独立开关", seg)
        self.assertIn("不自动启用", seg)
        table = _section(seg, "## 八、边界让行（状态链）")
        self.assertIn("只提前六项术语不自动启用合同", table)
        self.assertIn("“持续高燃／爆点密集”同时触发两者", table)

    def test_model_name_capitalisation(self):
        for p in _md_files():
            self.assertNotIn("seedance", p.read_text(encoding="utf-8"), str(p))
        self.assertIn("Seedance 2.5", SOURCE)

    def test_markdown_structure_clean(self):
        for p in _md_files():
            lines = p.read_text(encoding="utf-8").splitlines()
            fences = [i for i, l in enumerate(lines) if l.startswith("```")]
            self.assertEqual(len(fences) % 2, 0, (str(p), fences))
            infence = False
            prev = 0
            table_widths = []
            for i, l in enumerate(lines, 1):
                if l.startswith("```"):
                    infence = not infence
                    continue
                self.assertEqual(l, l.rstrip(), (str(p), "trailing whitespace", i))
                if infence:
                    continue
                self.assertEqual(l.count("`") % 2, 0, (str(p), "odd backticks", i))
                if l.startswith("#"):
                    level = len(l) - len(l.lstrip("#"))
                    if prev:
                        self.assertLessEqual(level, prev + 1, (str(p), "heading jump", i))
                    prev = level
                if l.startswith("|") and l.rstrip().endswith("|"):
                    table_widths.append(l.count("|"))
                else:
                    self.assertLessEqual(len(set(table_widths)), 1, (str(p), "table width", i))
                    table_widths = []
            self.assertLessEqual(len(set(table_widths)), 1, (str(p), "table width at EOF"))

    def test_enumeration_claims_match_actual_counts(self):
        defs = (ROOT / "references/combat-density.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"^\| [①②③④⑤⑥⑦] \|", defs, re.M)), 7)
        trans = (ROOT / "references/shot-transition-library.md").read_text(encoding="utf-8")
        blk = _section(trans, "## 十二种过渡手法", "## 固定机位")
        self.assertEqual(len([l for l in blk.splitlines() if l.startswith("| ") and not l.startswith("| ---") and not l.startswith("| 手法")]), 12)
        blk = _section(trans, "## 十一条衔接协议", "## 交付前自问")
        self.assertEqual(len([l for l in blk.splitlines() if re.match(r"^\d+\. ", l)]), 11)
        port = (ROOT / "references/style-porting.md").read_text(encoding="utf-8")
        blk = _section(port, "## 移植六项清单", "六项写进对应段")
        self.assertEqual(len([l for l in blk.splitlines() if l.startswith("| ") and not l.startswith("| ---") and not l.startswith("| 项")]), 6)
        para = (ROOT / "references/director-paradigms.md").read_text(encoding="utf-8")
        blk = _section(para, "## 二、范式家族", "## 三、")
        self.assertEqual(len([l for l in blk.splitlines() if l.startswith("| ") and not l.startswith("| ---") and not l.startswith("| 范式")]), 14)
        choreo = (ROOT / "references/fight-choreography.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"^\d+\. \*\*", _section(choreo, "## 八组攻防关系"), re.M)), 8)
        neg = (ROOT / "references/negative-constraints.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^### 3\.([1-8]) ", neg, re.M), ["1", "2", "3", "4", "5", "6", "7", "8"])

    def test_bare_md_references_exist(self):
        known = {p.name for p in _md_files()}
        missing = set()
        for p in _md_files():
            for name in re.findall(r"(?<![\w/.-])([a-z0-9-]+\.md)(?![\w])", p.read_text(encoding="utf-8")):
                if name not in known:
                    missing.add((p.name, name))
        self.assertEqual(missing, set())

    def test_json_code_blocks_parse(self):
        for p in _md_files():
            for block in re.findall(r"```json\s*\n(.*?)\n```", p.read_text(encoding="utf-8"), re.S):
                json.loads(block)

    def test_cross_script_nine_headers_and_cut_regex(self):
        check = (ROOT / "scripts/check_kling45_anime_prompt.py").read_text(encoding="utf-8")
        regress = (ROOT / "scripts/combat_regression.py").read_text(encoding="utf-8")
        hdrs = _section(check, "NINE_HEADERS = (", "\n)")
        self.assertIn("NINE_HEADERS = (", _section(regress, "HEADERS = (", "\n)").replace("HEADERS", "NINE_HEADERS"))
        self.assertEqual(re.findall(r'"\d\d｜[^"]+"', hdrs),
                         re.findall(r'"\d\d｜[^"]+"', _section(regress, "HEADERS = (", "\n)")))
        cut_check = re.search(r"CUT \(\\d\{2,\}\)｜[^\n]+", check).group(0)
        cut_regress = re.search(r"CUT \(\[0-9\]\{2,\}\)｜[^\n]+", regress).group(0)
        norm = lambda v: v.replace(r"\d", "[0-9]").replace(r"\n", "").strip('")')
        self.assertEqual(norm(cut_check), norm(cut_regress))

    def test_document_command_flags_match_target_script(self):
        mj = {"--ar", "--cref", "--oref", "--quality", "--raw"}
        bad = set()
        for p in _md_files():
            for script, rest in re.findall(r"python3(?: -B|-IB)? scripts/([a-z_]+\.py)([^\n`]*)", p.read_text(encoding="utf-8")):
                sp = ROOT / "scripts" / script
                if not sp.is_file():
                    bad.add((p.name, script, "MISSING_SCRIPT"))
                    continue
                defined = set(re.findall(r'add_argument\(\s*["\'](--[a-z][a-z0-9-]*)', sp.read_text(encoding="utf-8")))
                if not defined:
                    continue
                for flag in set(re.findall(r"--[a-z][a-z0-9-]*", rest)) - defined - mj:
                    bad.add((p.name, script, flag))
        self.assertEqual(bad, set())

    def test_tests_have_real_assertions_and_no_absolute_paths(self):
        for p in (ROOT / "tests").glob("*.py"):
            if p == Path(__file__):
                continue
            s = p.read_text(encoding="utf-8")
            count = len(re.findall(r"^\s*def test_", s, re.M))
            self.assertGreater(count, 0, str(p))
            self.assertGreaterEqual(s.count("self.assert") + s.count("self._run("), max(1, count // 2), str(p))
            self.assertNotIn("assertTrue(True)", s, str(p))
            self.assertNotRegex(s, r"""["']/(?:root|workspace)/""", str(p))

    def test_no_duplicate_sentence_drift(self):
        seen = {}
        for p in [ROOT / "SKILL.md"] + sorted((ROOT / "references").glob("*.md")):
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.startswith(("#", "|", "```")):
                    continue
                for piece in re.split(r"[。；]", line):
                    t = piece.strip()
                    if len(t) < 18 or re.search(r"CUT \d+｜", t):
                        continue
                    key = re.sub(r"[0-9]+(?:\.[0-9]+)?", "#", re.sub(r"\s+", "", t))
                    if key in seen and seen[key] != t:
                        self.assertEqual(seen[key], t, (str(p), key[:80]))
                    seen[key] = t


if __name__ == "__main__":
    unittest.main()
