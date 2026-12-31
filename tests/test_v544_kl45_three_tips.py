"""Guard the v5.4.4 single-source absorption of the KL4.5 three-tips video."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
CHAIN = (ROOT / "references/combat-logic-chain.md").read_text(encoding="utf-8")
CRAFT = (ROOT / "references/combat-craft.md").read_text(encoding="utf-8")
RECIPES2 = (ROOT / "references/fx-prompt-recipes-2.md").read_text(encoding="utf-8")


class TestV544KL45ThreeTips(unittest.TestCase):
    def test_version_genealogy(self):
        self.assertIn('version: "5.4.4"', ENTRY)
        self.assertIn("- **v5.4.4（", README)
        self.assertIn("公开版（v5.4.4）", SOURCE)
        self.assertLess(README.index("- **v5.4.4（"), README.index("- **v5.4.3（"))
        versions = set(re.findall(r'version: "(\d+\.\d+\.\d+)"', "\n".join(
            p.read_text(encoding="utf-8") for p in ROOT.rglob("*.md"))))
        self.assertEqual(versions, {"5.4.4"}, versions)
        self.assertEqual(len(list((ROOT / "references").glob("*.md"))), 69)

    def test_one_sentence_five_elements(self):
        self.assertIn("### 一句话五要素与反例对照", CHAIN)
        self.assertIn("坑底升起一道紫电缠绕的透明龙卷，倒灌的巨石被卷进风眼。", CHAIN)
        for tok in ("色彩", "动态", "空间", "特效", "破坏反馈"):
            self.assertIn(tok, CHAIN)
        self.assertIn("连形状都写死", CHAIN)
        self.assertIn("不设字数阈值与必填句式", CHAIN)
        self.assertIn("一句话五要素与反例对照", CHAIN.split("## 十二、边界让行")[1])

    def test_six_visual_expressions(self):
        self.assertIn("### 衬托力量感的六种视觉表现", CRAFT)
        for tok in ("01 力量蓄积", "02 高速运动", "03 接触爆发",
                    "04 环境反馈", "05 延迟破坏", "06 人物反应"):
            self.assertIn(tok, CRAFT)
        self.assertIn("速度看空气形变、力量看环境破坏、压迫感看对手反应", CRAFT)
        self.assertIn("拳锋连续击穿三层空气屏障，拖出一道紫电缠绕的透明螺旋冲击柱。", CRAFT)
        self.assertIn("身体在接触瞬间极度压缩，背后炸出两层透明冲击圆环，整个人像炮弹一样倒飞出去。", CRAFT)
        self.assertIn("不是每招必填的六项", CRAFT)
        self.assertIn("不设层数上限", CRAFT)

    def test_deferrals_and_no_new_hard_params(self):
        for tok in ("[减速器配额](combat-density.md#减速器配额)", "顿帧三级",
                    "一次停滞只用一种", "不写焦段／光圈／物距"):
            self.assertIn(tok, CRAFT)
        self.assertIn("不新增字数阈值", CHAIN)
        for tok in ("24mm", "35mm", "T2.8", "f/1.4", "fps", "Seedance", "HappyHorse"):
            self.assertNotIn(tok, CRAFT.split("### 衬托力量感的六种视觉表现")[1].split("## 八、四维轮换")[0])
            self.assertNotIn(tok, CHAIN.split("### 一句话五要素与反例对照")[1].split("### 雪山武侠")[0])
        self.assertIn("一句话五要素", ENTRY)
        self.assertIn("衬托力量感的六种视觉表现", ENTRY)

    def test_third_tip_already_covered(self):
        self.assertIn("Itano Circus 板野马戏", RECIPES2)
        self.assertIn("多轨迹交织", RECIPES2)
        self.assertIn("补充第 34 段（v5.4.4 吸收）", SOURCE)
        self.assertIn("不重复吸收", SOURCE)


if __name__ == "__main__":
    unittest.main()
