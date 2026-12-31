"""Guard the v5.4.0 addition: 28-video method-layer coverage and boundary deferrals."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "references"
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
CONT = (REFS / "fx-prompt-recipes-2.md").read_text(encoding="utf-8")
FRST = (REFS / "fx-prompt-recipes.md").read_text(encoding="utf-8")


class TestV5312RecipesContinuation(unittest.TestCase):
    def test_version_counts_and_source_record(self):
        self.assertIn('version: "5.4.4"', ENTRY)
        self.assertIn("- **v5.4.4（", README)
        self.assertIn("公开版（v5.4.4）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)
        self.assertIn("69 份", README)
        self.assertIn("打斗特效提示词讲解短视频 28 段", SOURCE)
        self.assertIn("前 14 段", SOURCE)
        self.assertIn("后 14 段", SOURCE)
        self.assertIn("v5.3.12 按同一写法层规范增补后十四段讲解", SOURCE)

    def test_all_fourteen_new_topics_present(self):
        topics = [
            "Fluid Effects", "Combo Rush String", "Frame Freeze Impact",
            "虚幻引擎 5.3 LUMA", "Afterimage Trail", "控制画面四件事",
            "半写实", "奥术爆炸", "震屏五关键点", "仙侠立体法阵三段式",
            "碰撞接触与速度矢量采样", "法术爆炸效果·冲击", "Afterglow",
            "水墨六形态", "烟尘六形态", "能量五形态",
        ]
        for t in topics:
            self.assertIn(t, CONT, t)
        headings = re.findall(r"(?m)^## ([一二三四五六七八九十]+)、", CONT)
        self.assertEqual(len(headings), 16, headings)
        self.assertIn("## 十五、涂抹帧与板野马戏写法核对", CONT)
        self.assertIn("## 十六、边界让行（续配方）", CONT)
        self.assertIn("## 附：第 15–33 段讲解各自落在哪", CONT)
        rows = [l for l in CONT.split("## 附：第 15–33 段讲解各自落在哪", 1)[1].splitlines()
                if re.match(r"^\| (?:1[5-9]|2[0-8]) \|", l)]
        self.assertEqual(len(rows), 14)

    def test_morph_tables_counts(self):
        for title, n in (("### 水墨六形态", 6), ("### 烟尘六形态", 6), ("### 能量五形态", 5)):
            body = CONT.split(title, 1)[1].split("### ", 1)[0].split("## ", 1)[0]
            rows = [l for l in body.splitlines() if l.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", l)]
            self.assertEqual(len(rows) - 1, n, (title, len(rows) - 1))
        for term in ("漩涌", "墨镜开裂", "墨团溅身", "墨身消散",
                     "烟雾穿透", "烟尘余散", "闪电风暴", "碎屑剥离", "能量还原"):
            self.assertIn(term, CONT, term)

    def test_entry_and_cross_links(self):
        self.assertIn("[特效配方·续](references/fx-prompt-recipes-2.md)", ENTRY)
        self.assertIn("[特效配方·续](fx-prompt-recipes-2.md)", FRST)
        self.assertIn("[特效配方·续](fx-prompt-recipes-2.md)",
                      (REFS / "fx-selection.md").read_text(encoding="utf-8"))
        def reach():
            LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
            s = {(ROOT / "SKILL.md").resolve()}
            todo = list(s)
            while todo:
                p = todo.pop()
                for m in LINK.finditer(p.read_text(encoding="utf-8")):
                    t = m.group(1).split("#")[0]
                    if not t or t.startswith("http"):
                        continue
                    q = (p.parent / t).resolve()
                    if q.is_file() and q.suffix == ".md" and q not in s:
                        s.add(q)
                        todo.append(q)
            return s
        self.assertIn((REFS / "fx-prompt-recipes-2.md").resolve(), reach())

    def test_boundary_deferrals_present(self):
        required = [
            "命中瞬间按顿帧", "不占独立慢镜／定格镜次数", "一次只用一种",
            "不自动启用", "主光一色", "不新增 3D 渲染参数",
            "不新增输出格式", "不新增 Seedance 平台字段或模板",
            "顿帧那一拍机位不动", "负面词写进 09 禁项", "可选笔而不是必填项",
            "不覆盖二维手绘主线", "按[展示型战斗](showcase-and-scale.md)六阶段",
        ]
        for s in required:
            self.assertIn(s, CONT, s)

    def test_links_anchors_tables_and_no_promo_residue(self):
        LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        for m in LINK.finditer(CONT):
            tgt = m.group(1)
            path, _, frag = tgt.partition("#")
            fpath = (REFS / path) if path else (REFS / "fx-prompt-recipes-2.md")
            self.assertTrue(fpath.is_file(), (tgt,))
            if frag:
                titles = re.findall(r"(?m)^#+ (.+)$", fpath.read_text(encoding="utf-8"))
                slugs = {re.sub(r"[^\w\s-]", "", t.lower().strip()).replace(" ", "-") for t in titles}
                self.assertIn(frag, slugs, (tgt,))
        lines = CONT.splitlines()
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
        for promo in ("依依学妹", "老地方", "345", "666", "悄悄研究", "打包成skill"):
            self.assertNotIn(promo, CONT, promo)


if __name__ == "__main__":
    unittest.main()
