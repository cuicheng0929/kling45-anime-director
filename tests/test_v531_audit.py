"""Guard the v5.3.1 full-package conflict audit: links, headings, terminology, budgets."""

import collections
import glob
import os
import re
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")


def _slug(text):
    cleaned = re.sub(r"[^\w\u4e00-\u9fff\- ]", "", unicodedata.normalize("NFKC", text).lower())
    return re.sub(r" +", "-", cleaned.strip())


def _all_md():
    return sorted(str(p.relative_to(ROOT)) for p in ROOT.glob("**/*.md"))


class TestV531FullAudit(unittest.TestCase):
    def test_version_and_source_label(self):
        self.assertIn('version: "5.4.2"', ENTRY)
        self.assertIn("v5.4.2", (ROOT / "README.md").read_text(encoding="utf-8"))
        source = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
        self.assertIn("v5.4.2", source)
        self.assertIn("公开版（v5.4.2）", source)

    def test_no_broken_links_or_anchors(self):
        docs = _all_md()
        heads = {
            p: {_slug(l.lstrip("#").strip()) for l in (ROOT / p).read_text(encoding="utf-8").splitlines()
                if l.startswith("#")}
            for p in docs
        }
        broken = []
        for p in docs:
            for raw in re.findall(r"\]\(([^)]+)\)", (ROOT / p).read_text(encoding="utf-8")):
                if raw.startswith(("http", "mailto")):
                    continue
                path, _, frag = raw.partition("#")
                target = os.path.normpath(os.path.join(os.path.dirname(p), path)) if path else p
                if not (ROOT / target).is_file():
                    broken.append((p, raw, "FILE"))
                elif frag and _slug(frag) not in heads.get(target, set()):
                    broken.append((p, raw, "ANCHOR"))
        self.assertEqual(broken, [])

    def test_no_duplicate_level2_headings_in_references(self):
        names = collections.defaultdict(list)
        for p in sorted((ROOT / "references").glob("*.md")):
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.startswith("## "):
                    names[re.sub(r"^##\s+", "", line).strip()].append(p.name)
        dups = {k: v for k, v in names.items() if len(v) > 1}
        self.assertEqual(dups, {})

    def test_every_reference_reachable_from_entry(self):
        seen = {"SKILL.md"}
        stack = ["SKILL.md"]
        while stack:
            p = stack.pop()
            for raw in re.findall(r"\]\(([^)]+)\)", (ROOT / p).read_text(encoding="utf-8")):
                if raw.startswith(("http", "mailto")):
                    continue
                path = raw.split("#")[0]
                if not path:
                    continue
                target = os.path.normpath(os.path.join(os.path.dirname(p), path))
                if (ROOT / target).is_file() and target not in seen:
                    seen.add(target)
                    stack.append(target)
        refs = {"references/" + p.name for p in (ROOT / "references").glob("*.md")}
        self.assertEqual(len(refs), 69)
        self.assertEqual(refs - seen, set())

    def test_no_legacy_draft_terms(self):
        # README/SOURCE may quote the retired term when documenting the audit.
        for p in ["SKILL.md"] + sorted(str(x.relative_to(ROOT)) for x in (ROOT / "references").glob("*.md")):
            text = (ROOT / p).read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(?<![A-Za-z])[AB] ?稿", p)

    def test_boundary_tables_on_all_new_modules(self):
        modules = [
            "highspeed-combat.md", "combat-camera-library.md", "fx-fluid-anchor.md",
            "character-combat-style.md", "micro-expression-acting.md",
            "ultimate-and-settlement.md", "model-adapters.md", "series-consistency.md",
            "beat-state-contract.md", "director-paradigms.md", "negative-constraints.md",
            "video-reverse-analysis.md", "route-map.md", "showcase-and-scale.md",
        ]
        for name in modules:
            text = (ROOT / "references" / name).read_text(encoding="utf-8")
            self.assertIn("## ", text)
            self.assertIn("边界", text)
            self.assertIn("|---", text)

    def test_three_layer_count_reconciliation(self):
        text = (ROOT / "references/beat-state-contract.md").read_text(encoding="utf-8")
        self.assertIn("三套数字怎么看", text)
        self.assertIn("段管节奏起伏，镜管切点与取景，拍管状态继承与接触位置", text)
        self.assertIn("8–14 拍", text)
        self.assertIn("不叠加成四套必须同时满足的指标", text)

    def test_json_camera_dual_schema_disambiguated(self):
        text = (ROOT / "references/beat-state-contract.md").read_text(encoding="utf-8")
        self.assertIn("`shots[].camera`", text)
        self.assertIn("不替换、不改写", text)
        self.assertIn("可选的内部审计对象", text)

    def test_platform_budget_takes_stricter(self):
        text = (ROOT / "references/model-adapters.md").read_text(encoding="utf-8")
        self.assertIn("按目标平台取严者", text)
        self.assertIn("更严的一档", text)

    def test_slowdown_categories_separated(self):
        text = (ROOT / "references/highspeed-combat.md").read_text(encoding="utf-8")
        for phrase in ["三类减速分开算", "不计独立配额", "计入[减速器配额]", "默认最多一个"]:
            self.assertIn(phrase, text)

    def test_happyhorse_in_entry_and_multiplayer_single_source(self):
        self.assertIn("HappyHorse 1.0 短句与保守预算", ENTRY)
        text = (ROOT / "references/character-combat-style.md").read_text(encoding="utf-8")
        self.assertIn("为主口径", text)
        self.assertIn("series-consistency.md#六多人调度", text)

    def test_seven_writing_choices_unchanged(self):
        for name in ["九段精准分镜", "剧本故事流", "极简单段", "物性与因果",
                     "声音驱动", "一镜到底", "结构化 JSON"]:
            self.assertIn(name, ENTRY)
        self.assertIn("不是第八种写法", (ROOT / "references/beat-state-contract.md").read_text(encoding="utf-8"))

    def test_no_pycache_in_source_tree(self):
        self.assertEqual(list(ROOT.glob("**/__pycache__")), [])
        self.assertEqual(list(ROOT.glob("**/*.pyc")), [])


if __name__ == "__main__":
    unittest.main()
