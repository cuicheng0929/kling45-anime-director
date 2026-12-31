"""Guard the v5.4.0 decision-tree, intra-page consistency and distribution audit."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
REFS = ROOT / "references"


def _ref(name):
    return (REFS / name).read_text(encoding="utf-8")


def _section(text, start, end=None):
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(end, i + len(start)) if end else len(text)
    return text[i:j if j > 0 else len(text)]


class TestV534DecisionAndConsistencyAudit(unittest.TestCase):
    def test_version_and_release_notes(self):
        self.assertIn('version: "5.4.4"', ENTRY)
        self.assertIn("- **v5.4.4（", README)
        self.assertIn("公开版（v5.4.4）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)

    def test_json_beat_field_additive_not_replacement(self):
        entry = _section(ENTRY, "## 06 把导演设计编入目标写法", "## 07 ")
        self.assertIn("`shots[].camera`", entry)
        self.assertIn("`action_chain`", entry)
        self.assertIn("附加", entry)
        self.assertIn("不用 `beat.camera` 替换正文镜头句", entry)
        contract = _section(_ref("beat-state-contract.md"), "## 八、边界让行（状态链）")
        self.assertIn("作为附加字段嵌入", contract)
        self.assertIn("不替换正文镜头句", contract)

    def test_ultimate_body_matches_boundary_table_scope(self):
        body = _section(_ref("ultimate-and-settlement.md"), "## 六、一打多", "## 七、")
        self.assertIn("用于 3 人以上、指定胜负的多人终结", body)
        self.assertIn("未指定胜负的一打多", body)
        table = _section(_ref("ultimate-and-settlement.md"), "## 八、边界让行（大招）")
        self.assertIn("未指定胜负的短片不强制结算", table)

    def test_all_boundary_headings_disambiguated(self):
        heads = [l.strip() for p in REFS.glob("*.md") for l in p.read_text(encoding="utf-8").splitlines()
                 if l.startswith("## ") and "让行" in l]
        self.assertEqual(len(heads), 18)
        for h in heads:
            self.assertTrue(h == "## 十二、边界与让行" or
                            re.match(r"^## .*边界让行（[^）]+）$", h), h)
        self.assertEqual(len(set(heads)), len(heads))

    def test_first_last_frame_synonym_declared_at_entry(self):
        self.assertIn("首尾图即首尾帧", ENTRY)
        self.assertIn("全包同义", ENTRY)

    def test_chapter_numbering_continuous(self):
        cn = "一二三四五六七八九十"
        for p in sorted(REFS.glob("*.md")):
            seq = []
            for l in p.read_text(encoding="utf-8").splitlines():
                m = re.match(r"^##\s+([一二三四五六七八九十]+)、", l)
                if m:
                    s = m.group(1)
                    seq.append(cn.index(s) + 1 if s in cn else 10 + cn.index(s[1:]) + 1)
            self.assertEqual(seq, list(range(1, len(seq) + 1)), p.name)

    def test_no_priority_cycle_between_modules(self):
        defers = {}
        for p in sorted(REFS.glob("*.md")):
            s = p.read_text(encoding="utf-8")
            targets = set()
            for m in re.finditer(r"冲突时以[^。；\n]{0,80}?为准", s):
                targets.update(re.findall(r"\(([a-z0-9-]+\.md)", m.group(0)))
            if targets:
                defers[p.name] = targets
        for a, bs in defers.items():
            for b in bs:
                self.assertNotIn(a, defers.get(b, set()), f"priority cycle: {a} <-> {b}")

    def test_cut_and_event_timecode_arithmetic(self):
        for p in sorted(ROOT.glob("**/*.md")):
            seq = []
            for i, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                m = re.search(r"CUT\s*(\d+)\s*｜\s*([\d.]+)[–-]([\d.]+)s", l)
                if m:
                    start, end = float(m.group(2)), float(m.group(3))
                    self.assertLess(start, end, f"{p.name}:{i}")
                    seq.append((int(m.group(1)), start, end))
                elif seq:
                    for a, b in zip(seq, seq[1:]):
                        if b[0] == a[0] + 1:
                            self.assertAlmostEqual(a[2], b[1], places=3, msg=f"{p.name}:{i}")
                    seq = []

    def test_fixed_format_literals_consistent(self):
        cut = re.compile(r"^CUT \d+｜[\d.]+–[\d.]+s$")
        nine = re.compile(r"^【0[1-9]｜[^】]+】$")
        for p in sorted(ROOT.glob("**/*.md")):
            for i, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                t = l.strip()
                if re.match(r"^CUT \d+[｜|]", t):
                    self.assertRegex(t, cut, f"{p.name}:{i}")
                if re.match(r"^【0[1-9]｜", t):
                    self.assertRegex(t, nine, f"{p.name}:{i}")

    def test_entry_frontmatter_and_route_parity(self):
        self.assertTrue(ENTRY.startswith("---\n"))
        fm = ENTRY.split("---", 2)[1]
        self.assertIn("name: kling45-anime-director", fm)
        self.assertIn('version: "5.4.4"', fm)
        self.assertIn("HappyHorse", ENTRY)
        self.assertIn("十四个范式家族", ENTRY)
        self.assertIn("八组取最高风险", ENTRY)
        self.assertEqual(ENTRY.count("1. 九段精准分镜"), 1)
        self.assertEqual(ENTRY.count("7. 结构化 JSON"), 1)

    def test_entry_summary_terms_exist_in_body(self):
        pairs = {
            "highspeed-combat.md": ["有效速度", "空间—动量—因果表", "五段接力", "载体路由", "两级审核"],
            "combat-camera-library.md": ["十机位公式", "速度档", "镜头规格", "凝滞", "尾帧前摇"],
            "fx-fluid-anchor.md": ["流体做主体", "锚点 + 撞击位置 + 物理反馈", "六要素公式", "四件套"],
            "ultimate-and-settlement.md": ["释放资格", "十阶段结构", "穿场门槛", "五层大招合同", "双威胁同框"],
            "beat-state-contract.md": ["先立项目合同", "密度基线", "beat 字段", "复杂度预算", "硬错误", "降负顺序", "高燃映射"],
            "video-reverse-analysis.md": ["observed", "inferred", "unknown", "user_attested", "单镜单元"],
        }
        for name, terms in pairs.items():
            body = _ref(name)
            for t in terms:
                self.assertIn(t, body, f"{name}: {t}")

    def test_no_problematic_distribution_artifacts(self):
        for p in ROOT.rglob("*"):
            if p.is_dir():
                continue
            rel = p.relative_to(ROOT).as_posix()
            self.assertNotIn("__pycache__", rel, rel)
            self.assertFalse(p.name.endswith(".pyc"), rel)
            self.assertFalse(p.is_symlink(), rel)


if __name__ == "__main__":
    unittest.main()
