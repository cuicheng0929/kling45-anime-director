"""Guard the v5.3.0 fusion: state-chain, paradigms, negatives, reverse analysis, routes, showcase."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")

NEW_MODULES = {
    "beat-state-contract": ["项目合同", "密度基线", "end_state", "start_state", "contact_offset_sec",
                            "复杂度预算", "硬错误", "降负顺序", "high_energy_map", "不是帧级承诺", "边界让行"],
    "director-paradigms": ["范式", "十四个", "声音—剪辑因果", "表演—受击反馈", "威胁—反制窗口",
                           "镜头参与战斗", "一主一辅", "不能互相替代", "边界让行"],
    "negative-constraints": ["先锁定，再禁止", "选用算法", "画面污染", "人数结构专项", "转正向", "边界让行"],
    "video-reverse-analysis": ["observed", "inferred", "unknown", "user_attested", "时间轴优先",
                               "单镜单元", "不可照抄", "边界让行"],
    "route-map": ["0–1", "state_after", "state_before", "场景是战术装置", "破坏要递进",
                  "转场", "双轨", "边界让行"],
    "showcase-and-scale": ["展示不等于战斗", "五段因果链", "Element Profile", "六段式",
                           "介质—几何—战术—结果", "状态连续", "视觉主语", "边界让行"],
}


class V53Fusion(unittest.TestCase):
    def test_version_and_counts(self):
        self.assertIn('version: "5.4.1"', ENTRY)
        self.assertIn("v5.4.1", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("v5.4.1", (ROOT / "SOURCE.md").read_text(encoding="utf-8"))
        refs = list((ROOT / "references").glob("*.md"))
        self.assertEqual(len(refs), 69)
        self.assertIn("69 份", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_new_modules_are_routed_and_bounded(self):
        for name, needles in NEW_MODULES.items():
            with self.subTest(module=name):
                self.assertIn(f"references/{name}.md", ENTRY)
                page = (ROOT / "references" / f"{name}.md").read_text(encoding="utf-8")
                self.assertTrue(page.startswith("# "), page[:40])
                for needle in needles:
                    self.assertIn(needle, page)

    def test_boundary_tables_are_present(self):
        for name in NEW_MODULES:
            page = (ROOT / "references" / f"{name}.md").read_text(encoding="utf-8")
            self.assertIn("| 本页做法 | 与既有规则的关系 | 怎么让行 |", page, name)

    def test_five_question_headings_are_unique(self):
        heads = []
        for path in sorted((ROOT / "references").glob("*.md")):
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.startswith("## ") and line.rstrip().endswith("五问"):
                    heads.append((path.name, line.strip("# ").strip()))
        names = [h for _, h in heads]
        self.assertEqual(len(names), len(set(names)), f"duplicate five-question headings: {heads}")
        self.assertGreaterEqual(len(names), 13)

    def test_high_energy_block_is_not_a_global_default(self):
        page = (ROOT / "references/beat-state-contract.md").read_text(encoding="utf-8")
        self.assertIn("只在委托明确要", page)
        self.assertIn("未要求时不预设", page)
        # frame-level promises stay out
        self.assertIn("不是帧级承诺", page)
        self.assertNotIn("保证 60 帧", page)
        self.assertNotIn("绝不掉帧", page)

    def test_negative_library_respects_existing_negative_slots(self):
        page = (ROOT / "references/negative-constraints.md").read_text(encoding="utf-8")
        self.assertIn("09 或 01", page)
        self.assertIn("无 `negative_prompt`", page)
        self.assertIn("不写空泛词", page)
        # the library is a checklist, not a fixed tail to copy wholesale
        self.assertIn("不是每次整段复制的固定尾巴", page)

    def test_reverse_analysis_refuses_to_invent_parameters(self):
        page = (ROOT / "references/video-reverse-analysis.md").read_text(encoding="utf-8")
        self.assertIn("不虚构镜头参数", page)
        self.assertIn("先完成分析", page)
        self.assertIn("标 `inferred` 或 `unknown`", page)

    def test_route_map_keeps_annotations_out_of_footage(self):
        page = (ROOT / "references/route-map.md").read_text(encoding="utf-8")
        self.assertIn("标注不入成片", page)
        self.assertIn("路线图是空间预演，不是最终画面", page)

    def test_happyhorse_and_profile_boundary(self):
        page = (ROOT / "references/model-adapters.md").read_text(encoding="utf-8")
        self.assertIn("HappyHorse 1.0", page)
        self.assertIn("画像与保守预算分开记", page)
        self.assertIn("平台未知时用最保守回退", page)

    def test_existing_invariants_still_hold(self):
        self.assertIn("80% 放权，20% 精雕", ENTRY)
        self.assertIn("九段精准分镜", ENTRY)
        self.assertIn("硬切、跳切、直接切同样合法",
                      (ROOT / "references/shot-transition-library.md").read_text(encoding="utf-8"))
        self.assertIn("白闪默认留给三级",
                      (ROOT / "references/fx-prompt-recipes.md").read_text(encoding="utf-8"))
        hs = (ROOT / "references/highspeed-combat.md").read_text(encoding="utf-8")
        self.assertIn("这是一个**可选模式**", hs)
        # beat chain is an audit layer, never an eighth writing format
        self.assertIn("不是第八种写法", (ROOT / "references/beat-state-contract.md").read_text(encoding="utf-8"))
        menu = re.findall(r"(?m)^> \d\. ", ENTRY)
        self.assertEqual(len(menu), 7)

    def test_tool_app_is_recorded_but_not_packaged(self):
        source = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
        self.assertIn("RuiC-oc-ferry", source)
        self.assertIn("不入包", source)
        self.assertIn("AIGC_202608_fight_videos", source)
        # no SKILL.md or prompt files leaked in from the desktop app
        self.assertFalse(any("ferry" in p.name.lower() for p in ROOT.rglob("*")))

    def test_links_resolve(self):
        for path in [ROOT / "SKILL.md"] + sorted((ROOT / "references").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if link.startswith(("http", "mailto")):
                    continue
                target, _, anchor = link.partition("#")
                if target:
                    tgt = (path.parent / target).resolve() if path.parent.name == "references" else (ROOT / target).resolve()
                    self.assertTrue(tgt.is_file(), f"{path.name} -> {link}")
                    if anchor and tgt.suffix == ".md":
                        norm = lambda x: re.sub(r"[^\w\u4e00-\u9fff]", "", x).lower()
                        heads = [norm(re.sub(r"^#+\s*", "", l)) for l in tgt.read_text(encoding="utf-8").splitlines() if l.startswith("#")]
                        self.assertIn(norm(anchor), heads, f"{path.name} -> {link}")


if __name__ == "__main__":
    unittest.main()
