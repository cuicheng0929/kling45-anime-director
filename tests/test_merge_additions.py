"""Guard the v5 merge additions: reachable modules, boundaries and conflict fixes."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")

NEW_MODULES = {
    "shot-transition-library": ["十二种过渡手法", "帧接续", "十一条衔接协议", "不覆盖本包既有规则"],
    "combat-craft": ["风格档", "三笔账", "命中节拍八环", "身体动作六层", "冲击帧", "切点承接七法", "不覆盖本包既有规则"],
    "combat-density": ["七条护栏", "减速器配额", "打戏节奏零件", "动作可行性分级", "豁免", "不覆盖本包既有规则"],
    "failure-diagnosis": ["故障诊断表", "做加法的顺序", "不覆盖本包既有规则"],
    "style-porting": ["移植六项清单", "风格库总目（84 式）", "不覆盖本包既有规则"],
    "anti-ai-texture": ["六条真实感规则", "反 AI 图像纪律", "角色设定图（四视图）", "不覆盖本包既有规则"],
    "scene-anchors": ["场景卡", "东方玄幻", "时间、天气、光影、色调映射", "不覆盖本包既有规则"],
    "nine-panel-storyboard": ["九镜节拍", "连续性圣经", "变化矩阵", "不覆盖本包既有规则"],
}


class MergeAdditions(unittest.TestCase):
    def test_version_bumped(self):
        self.assertIn('version: "5.4.0"', ENTRY)
        self.assertIn("v5.4.0", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("v5.4.0", (ROOT / "SOURCE.md").read_text(encoding="utf-8"))

    def test_new_modules_are_routed_and_bounded(self):
        for name, needles in NEW_MODULES.items():
            with self.subTest(module=name):
                self.assertIn(f"references/{name}.md", ENTRY)
                page = (ROOT / "references" / f"{name}.md").read_text(encoding="utf-8")
                self.assertTrue(page.startswith("# "), page[:40])
                for needle in needles:
                    self.assertIn(needle, page)

    def test_counts_match_actual_inventory(self):
        refs = list((ROOT / "references").glob("*.md"))
        self.assertEqual(len(refs), 69)
        self.assertIn("69 份", (ROOT / "README.md").read_text(encoding="utf-8"))
        entries = re.findall(r"(?m)^- \*\*.+?｜", (ROOT / "references/style-porting.md").read_text(encoding="utf-8"))
        self.assertEqual(len(entries), 84)
        source = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
        self.assertNotIn("增补七份", source)
        self.assertIn("增补八份", source)

    def test_high_density_guardrails_yield_to_existing_rules(self):
        page = (ROOT / "references/combat-density.md").read_text(encoding="utf-8")
        for case in ("慢戏", "一击必杀", "纯斗法", "巨兽"):
            self.assertIn(case, page)
        self.assertIn("不构成艺术否决", page)

    def test_transitions_are_optional_and_hard_cuts_preserved(self):
        page = (ROOT / "references/shot-transition-library.md").read_text(encoding="utf-8")
        self.assertNotIn("切点要有可见过渡过程", page)
        self.assertNotIn("仍不得干硬切", page)
        self.assertNotIn("默认改写为连续运动", page)
        for phrase in ("不是文戏必用规则", "硬切、跳切、直接切同样合法", "按委托保留原签名"):
            self.assertIn(phrase, page)

    def test_rhythm_segment_is_not_a_cut_constraint(self):
        page = (ROOT / "references/combat-density.md").read_text(encoding="utf-8")
        self.assertNotIn("每段约 2–3 秒是硬约束", page)
        for phrase in ("不是九段 CUT 的硬约束", "纯斗法、隔空法术对轰、远程狙击按豁免表"):
            self.assertIn(phrase, page)

    def test_input_paths_stay_single_frame_or_collage(self):
        pages = [
            (ROOT / "references/combat-density.md").read_text(encoding="utf-8"),
            (ROOT / "references/anti-ai-texture.md").read_text(encoding="utf-8"),
        ]
        for page in pages:
            self.assertNotIn("参考图上限约四张", page)
            self.assertNotIn("保持 @图1", page)
            self.assertIn("首帧多格拼图", page)
        self.assertNotIn("@图1", pages[1])

    def test_anchor_repetition_follows_80_20(self):
        for name in ("anti-ai-texture", "failure-diagnosis", "nine-panel-storyboard"):
            page = (ROOT / "references" / f"{name}.md").read_text(encoding="utf-8")
            self.assertNotIn("逐镜抄全锚点", page)
            self.assertIn("不逐镜堆砌", page)

    def test_combat_numbers_and_signatures_do_not_fight_existing_rules(self):
        craft = (ROOT / "references/combat-craft.md").read_text(encoding="utf-8")
        self.assertNotIn("白闪只属于三级", craft)
        self.assertNotIn("一次爆发只用一色", craft)
        self.assertNotIn("残影只用于高速变向", craft)
        self.assertIn("风格化频闪", craft)
        self.assertIn("多重残像", craft)
        self.assertIn("不计入独立慢镜/定格配额", craft)

    def test_mj_prefix_remains_exempt_from_anti_ai_word_ban(self):
        page = (ROOT / "references/anti-ai-texture.md").read_text(encoding="utf-8")
        self.assertIn("MJ v9 固定前缀原文不受本页禁词表约束", page)


if __name__ == "__main__":
    unittest.main()
