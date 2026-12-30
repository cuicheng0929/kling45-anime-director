"""Guard the v5.4.3 single-source absorption of the five additional combat videos."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
CHAIN = (ROOT / "references/combat-logic-chain.md").read_text(encoding="utf-8")
CONT = (ROOT / "references/fx-prompt-recipes-2.md").read_text(encoding="utf-8")


class TestV543VideoAdditions(unittest.TestCase):
    def test_version_genealogy(self):
        self.assertIn('version: "5.4.3"', ENTRY)
        self.assertIn("- **v5.4.3（", README)
        self.assertIn("公开版（v5.4.3）", SOURCE)
        self.assertLess(README.index("- **v5.4.3（"), README.index("- **v5.4.2（"))
        self.assertLess(README.index("- **v5.4.2（"), README.index("- **v5.4.1（"))
        self.assertIn("v5.4.3 按单真源增量吸收", SOURCE)
        self.assertIn("v5.4.2 把", SOURCE)

    def test_no_duplicate_current_version_in_tests(self):
        versions = set()
        for p in (ROOT / "tests").glob("*.py"):
            versions.update(re.findall(r'version: "(5\.\d+\.\d+)"', p.read_text(encoding="utf-8")))
        self.assertEqual(versions, {"5.4.3"}, versions)

    def test_three_questions_and_two_story_chains(self):
        for tok in ("打击感三问", "力从哪来", "疼怎么给", "特效怎么写才酷炫",
                    "雪山武侠双色对撞分镜链", "仙侠双女高机动分镜链",
                    "十一、打击感三问与题材分镜链样例", "十二、边界让行（逻辑链）"):
            self.assertIn(tok, CHAIN, tok)
        snow = CHAIN.split("### 雪山武侠双色对撞分镜链")[1].split("### 仙侠双女高机动分镜链")[0]
        xianxia = CHAIN.split("### 仙侠双女高机动分镜链")[1].split("## 十二、边界让行")[0]
        self.assertEqual(len(re.findall(r"^\| \d+ \|", snow, re.M)), 14)
        self.assertEqual(len(re.findall(r"^\| \d+ \|", xianxia, re.M)), 13)
        self.assertIn("赤焰", snow)
        self.assertIn("青色剑气", snow)
        self.assertIn("瞳孔转场", snow)
        self.assertIn("浓烟转场", snow)
        self.assertIn("战伞", xianxia)
        self.assertIn("第一人称仰视特写", xianxia)

    def test_smear_and_itano_in_recipes_continuation(self):
        for tok in ("Smear Frame 涂抹帧", "起手蓄力瞬间锁清", "扇形流体残影弧线",
                    "收刀瞬间叠一层冲击帧", "Itano Circus 板野马戏",
                    "多轨迹交织", "极端透视变化", "高速摄影机调度",
                    "三层速度差", "十五、涂抹帧与板野马戏写法核对",
                    "十六、边界让行（续配方）"):
            self.assertIn(tok, CONT, tok)
        self.assertIn("| 29 | Smear Frame 涂抹帧 |", CONT)
        self.assertIn("| 30 | Itano Circus 板野马戏运镜 |", CONT)
        self.assertIn("| 31 | 雪山武侠打斗分镜链 |", CONT)
        self.assertIn("| 32 | 仙侠双女主打斗分镜链 |", CONT)
        self.assertIn("| 33 | 打击感三原则", CONT)

    def test_source_registration_and_single_source(self):
        self.assertIn("补充 5 段（v5.4.3 吸收", SOURCE)
        for tok in ("29 Smear Frame", "30 Itano Circus", "31 雪山武侠", "32 仙侠双女主", "33 打击感三原则"):
            self.assertIn(tok, SOURCE)
        self.assertIn("原视频、画面与配音不随本包分发", SOURCE)
        self.assertIn("引流话术不入包", SOURCE)
        self.assertIn("打击感三问与雪山／仙侠分镜链样例", ENTRY)
        self.assertIn("涂抹帧与板野马戏写法核对", ENTRY)
        # 单真源：未新增参考文件，仍为 69 份
        self.assertEqual(len(list((ROOT / "references").glob("*.md"))), 69)

    def test_no_new_hard_params_or_platform_fields(self):
        added = CHAIN.split("## 十一、打击感三问与题材分镜链样例")[1].split("## 逐拍五问")[0]
        recipes_added = CONT.split("## 十五、涂抹帧与板野马戏写法核对")[1].split("## 十六、边界让行")[0]
        for body in (added, recipes_added):
            for tok in ("24mm", "35mm", "T2.8", "f/1.4", "Seedance", "MiniMax", "120fps", "60fps"):
                self.assertNotIn(tok, body, tok)
        self.assertIn("不写焦段／光圈／物距", CHAIN)
        self.assertIn("不新增焦段、机位参数或运镜次数上限", CONT)
        self.assertIn("一次停滞只用一种", CHAIN)
        self.assertIn("一次停滞只用一种", CONT)
        self.assertIn("「黑白冲击帧」按[减速器配额](combat-density.md#减速器配额)处理", CHAIN)
        self.assertIn("两处不同时按独立黑白闪实现", CHAIN)
        self.assertIn("短震与长震二选一", CONT)
        self.assertIn("黑白闪配额", CHAIN)

    def test_all_angle_link_and_phrase_consistency(self):
        """一次性全角度审计修复：同文字链接路由分歧与镜头参数正面句式。"""
        self.assertNotIn("〔景别或焦段〕", CHAIN)
        self.assertIn("〔景别与取景尺度〕", CHAIN)
        recipes = (ROOT / "references/fx-prompt-recipes.md").read_text(encoding="utf-8")
        self.assertNotIn("[画法](style-examples.md)", recipes)
        self.assertIn("[风格示例](style-examples.md)", recipes)
        evals = (ROOT / "evals/README.md").read_text(encoding="utf-8")
        self.assertNotIn("[同镜示例](../references/input-and-delivery.md#起稿前保留依据)", evals)
        self.assertIn("[起稿前保留依据](../references/input-and-delivery.md#起稿前保留依据)", evals)
        fx_sel = (ROOT / "references/fx-selection.md").read_text(encoding="utf-8")
        self.assertNotIn("[九段分工](2d-effects-direction.md)", fx_sel)
        self.assertIn("[写回九段正文](2d-effects-direction.md)", fx_sel)
        lex = (ROOT / "references/fx-craft-lexicon.md").read_text(encoding="utf-8")
        self.assertNotIn("[七种写法](../SKILL.md#01-接住委托)", CHAIN + lex)
        self.assertIn("[总控写法入口](../SKILL.md#01-接住委托)", CHAIN + lex)


if __name__ == "__main__":
    unittest.main()
