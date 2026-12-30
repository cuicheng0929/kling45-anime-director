"""Guard the v5.4.0 single-source merge: two new method-layer references and boundary deferrals."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "references"
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
CHAIN = (REFS / "combat-logic-chain.md").read_text(encoding="utf-8")
LEXICON = (REFS / "fx-craft-lexicon.md").read_text(encoding="utf-8")
LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def reachable():
    seen = {(ROOT / "SKILL.md").resolve()}
    todo = list(seen)
    while todo:
        p = todo.pop()
        for m in LINK.finditer(p.read_text(encoding="utf-8")):
            t = m.group(1).split("#")[0]
            if not t or t.startswith("http"):
                continue
            q = (p.parent / t).resolve()
            if q.is_file() and q.suffix == ".md" and q not in seen:
                seen.add(q)
                todo.append(q)
    return seen


class TestV540Merge(unittest.TestCase):
    def test_version_counts_and_source_record(self):
        self.assertIn('version: "5.4.3"', ENTRY)
        self.assertIn("- **v5.4.3（", README)
        self.assertIn("公开版（v5.4.3）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)
        self.assertIn("69 份", README)
        self.assertIn("v5.4.0 对 WorkBuddy 资料库／上传包与 GitHub 仓库", SOURCE)
        self.assertIn("Original Author: TomAI，Copyright © TomAI. All Rights Reserved.", SOURCE)

    def test_entry_and_cross_links(self):
        self.assertIn("[打戏逐拍逻辑链](references/combat-logic-chain.md)", ENTRY)
        self.assertIn("[东方特效五步法与观感词表](references/fx-craft-lexicon.md)", ENTRY)
        self.assertIn("逐拍逻辑链与镜头职责", ENTRY)
        self.assertIn("东方特效五步法与观感词表", ENTRY)
        self.assertIn("[打戏逐拍逻辑链](combat-logic-chain.md)",
                      (REFS / "combat-camera-library.md").read_text(encoding="utf-8"))
        self.assertIn("[打戏逐拍逻辑链](combat-logic-chain.md)",
                      (REFS / "combat-craft.md").read_text(encoding="utf-8"))
        self.assertIn("[东方特效五步法与观感词表](fx-craft-lexicon.md)",
                      (REFS / "fx-prompt-recipes.md").read_text(encoding="utf-8"))
        got = reachable()
        self.assertIn((REFS / "combat-logic-chain.md").resolve(), got)
        self.assertIn((REFS / "fx-craft-lexicon.md").resolve(), got)
        self.assertEqual(len([p for p in got if p.parent == REFS.resolve()]), 69)

    def test_logic_chain_topics(self):
        required = [
            "一、逐拍逻辑链十四步", "一攻→一应→一果→一续",
            "二、七层动作生成公式与三条核心法则", "反摆拍", "空间交战", "节奏分层",
            "三、动作衔接、落空与体型对比", "主动动作清晰", "武器与道具连续性",
            "四、镜头句式六项与镜头职责八项", "建立空间", "追随位移", "表达反制",
            "表达失衡", "展示弹道", "揭示结果", "稳定收尾",
            "五、按动作阶段选镜与三档强度搭配",
            "六、镜头目的性四原则与景别—视角对应", "30–60° 斜角",
            "七、切镜连续性记录八项",
            "八、动作因果链、动词规则与双向攻防", "武器双层参数",
            "九、武器双层参数与反击视觉压制六步",
            "十、镜头参与战斗、速度曲线与多人协战", "职责—窗口—接力",
            "十一、打击感三问与题材分镜链样例", "十二、边界让行（逻辑链）", "逐拍五问",
        ]
        for t in required:
            self.assertIn(t, CHAIN, t)

    def test_lexicon_topics(self):
        required = [
            "一、特效段五步法", "能量来源", "传播形态", "物理反馈", "粒子／余烬上限", "余韵",
            "二、中文原生词与节日焰火词替换", "剑气外放", "护体罡气", "墨迹晕染",
            "内劲透出", "受控定向爆裂", "稀疏微粒沿轨迹拖尾",
            "三、三层特效结构与能量四状态", "核心层", "主体层", "环境层",
            "聚集", "蓄势", "释放", "消散",
            "四、元素与色彩一致性", "五、变形宽银幕观感转译（可选画风笔）",
            "竖向拉长的椭圆高光", "横向拉出的细长条纹",
            "六、三联分镜的构图判据（制作侧，仅出图）", "不可立即解决的状态",
            "参考图只分析、不输入生成", "镜头账本与四项否决",
            "七、边界让行（词表）", "词表五问",
        ]
        for t in required:
            self.assertIn(t, LEXICON, t)

    def test_boundary_deferrals_present(self):
        chain = [
            "只作内部核对与详写取舍", "不新增时长上限", "计一次减速器配额",
            "命中瞬间按顿帧不占配额", "一次停滞只用一种",
            "分级按[战斗工艺](combat-craft.md#六冲击帧与反馈分级)单一口径",
            "显形走六阶段，不套大招压缩", "不自动启用 75% 占时与空档基线",
            "不把特效层变成每招必填", "纯文生不虚构已见图片",
        ]
        lex = [
            "五步法是描写顺序，不是新增必填字段", "普通接触允许完全没有发光、烟尘与粒子",
            "一次爆发仍以主光一色为主", "不新增 3D 渲染参数、不新增平台模板",
            "不另起强度刻度", "归在既有 3.7 画面污染与廉价贴图风险内，不另立第九组",
            "不新增焦段／光圈／物距字段", "不把受控随机带入视频正文",
            "与[首帧多格拼图参考法](input-and-delivery.md#首帧多格拼图参考法)和「用户明确提供实图照常继承」并行不悖",
        ]
        for s in chain:
            self.assertIn(s, CHAIN, s)
        for s in lex:
            self.assertIn(s, LEXICON, s)

    def test_links_anchors_tables_and_no_promo_residue(self):
        for text, base in ((CHAIN, REFS / "combat-logic-chain.md"),
                           (LEXICON, REFS / "fx-craft-lexicon.md")):
            for m in LINK.finditer(text):
                tgt = m.group(1)
                path, _, frag = tgt.partition("#")
                fpath = (base.parent / path).resolve() if path else base.resolve()
                self.assertTrue(fpath.is_file(), (tgt,))
                self.assertTrue(fpath.is_relative_to(ROOT), (tgt,))
                if frag:
                    titles = re.findall(r"(?m)^#+ (.+)$", fpath.read_text(encoding="utf-8"))
                    slugs = {re.sub(r"[^\w\s-]", "", t.lower().strip()).replace(" ", "-") for t in titles}
                    self.assertIn(frag, slugs, (tgt,))
            lines = text.splitlines()
            i = 0
            while i < len(lines):
                if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
                    hdr = lines[i].count("|")
                    j = i + 2
                    while j < len(lines) and lines[j].strip().startswith("|"):
                        self.assertEqual(lines[j].count("|"), hdr, (j + 1, lines[j]))
                        j += 1
                    i = j
                else:
                    i += 1
            for promo in ("依依学妹", "贞贞工坊", "老地方", "345", "666", "打包成skill", "抖音官方认证"):
                self.assertNotIn(promo, text, promo)

    def test_whole_repository_links_and_anchors(self):
        broken = []
        for p in reachable():
            for m in LINK.finditer(p.read_text(encoding="utf-8")):
                tgt = m.group(1)
                if tgt.startswith("http"):
                    continue
                path, _, frag = tgt.partition("#")
                if not path and not frag:
                    continue
                fpath = (p.parent / path).resolve() if path else p
                if not fpath.is_file() or fpath.suffix not in (".md", ".py"):
                    broken.append((str(p), tgt, "missing"))
                    continue
                if frag:
                    titles = re.findall(r"(?m)^#+ (.+)$", fpath.read_text(encoding="utf-8"))
                    slugs = {re.sub(r"[^\w\s-]", "", t.lower().strip()).replace(" ", "-") for t in titles}
                    if frag not in slugs:
                        broken.append((str(p), tgt, "anchor"))
        self.assertEqual(broken, [], broken[:20])


if __name__ == "__main__":
    unittest.main()
