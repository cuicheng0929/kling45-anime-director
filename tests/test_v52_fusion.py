"""Guard the v5.2.0 multi-source fusion: new modules, boundaries and non-absorbed conflicts."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")

NEW_MODULES = {
    "highspeed-combat": ["有效速度", "空间—动量—因果表", "五段接力", "载体路由", "位移驱动", "两级审核", "边界让行"],
    "combat-camera-library": ["十机位公式", "速度档", "景别与动作幅度匹配", "镜头规格", "一轴原则", "尾帧", "修正反馈表", "边界让行"],
    "fx-fluid-anchor": ["流体做主体", "锚点", "六要素公式", "压缩 → 蓄能 → 膨胀 → 吞吐", "法相", "剑阵", "结印", "御剑", "护体", "符箓", "边界让行"],
    "character-combat-style": ["主定位", "三档", "七字段", "劲气主色", "兵器节奏谱系", "跨集一致性", "权限表", "边界让行"],
    "micro-expression-acting": ["双层情绪", "载体行为", "时间顺序", "泄露信号", "七段骨架", "十二法则", "眼睛五阶段", "边界让行"],
    "ultimate-and-settlement": ["释放资格", "十阶段", "穿场门槛", "双威胁同框", "终结结算", "五层大招合同", "边界让行"],
    "model-adapters": ["Agnes", "三段式", "无负面提示词", "Seedance 2.0", "Seedance 2.5", "MiniMax H3", "六段式", "证据边界", "边界让行"],
    "series-consistency": ["状态变体", "台词语速", "口型纪律", "声音线", "地名条", "权限表", "法相", "边界让行"],
}


class V52Fusion(unittest.TestCase):
    def test_version_and_counts(self):
        self.assertIn('version: "5.4.2"', ENTRY)
        self.assertIn("v5.4.2", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("v5.4.2", (ROOT / "SOURCE.md").read_text(encoding="utf-8"))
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

    def test_trigger_word_is_not_absorbed(self):
        hits = []
        for path in (ROOT / "references").glob("*.md"):
            text = path.read_text(encoding="utf-8")
            if "BUNNY" in text:
                hits.append(path.name)
                self.assertIn("不吸收", text)
        self.assertLessEqual(len(hits), 1)

    def test_existing_invariants_still_hold(self):
        # 80/20, hard cut legality, white-flash default, main-colour default stay untouched
        entry = ENTRY
        self.assertIn("80% 放权，20% 精雕", entry)
        trans = (ROOT / "references/shot-transition-library.md").read_text(encoding="utf-8")
        self.assertIn("硬切、跳切、直接切同样合法", trans)
        fx = (ROOT / "references/fx-prompt-recipes.md").read_text(encoding="utf-8")
        self.assertIn("白闪默认留给三级", fx)
        # highspeed mode is optional, not a default
        hs = (ROOT / "references/highspeed-combat.md").read_text(encoding="utf-8")
        self.assertIn("这是一个**可选模式**", hs)
        self.assertIn("慢戏、留白、一击必杀、纯斗法", hs)

    def test_carrier_routes_cover_all_asset_types(self):
        page = (ROOT / "references/highspeed-combat.md").read_text(encoding="utf-8")
        for carrier in ("刃器", "长柄武器", "钝器", "远程武器", "徒手", "能力型", "飞行生物", "四足或多足", "机械或载具"):
            self.assertIn(carrier, page)

    def test_agnes_rules_convert_negatives(self):
        page = (ROOT / "references/model-adapters.md").read_text(encoding="utf-8")
        self.assertIn("逐条转成同义的正面表述", page)
        self.assertIn("negative_prompt", page)
        self.assertIn("负面转正向对照", page)

    def test_ultimate_requires_settlement(self):
        page = (ROOT / "references/ultimate-and-settlement.md").read_text(encoding="utf-8")
        self.assertIn("装饰性失败", page)
        self.assertIn("0.35–0.60 秒", page)
        self.assertIn("不以主角举武器站立收尾", page)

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
