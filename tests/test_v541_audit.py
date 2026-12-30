"""Guard the v5.4.1 one-pass 18-dimension audit: conflicts, deferral propagation and contracts."""

import collections
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "references"
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
RECIPES = (REFS / "fx-prompt-recipes.md").read_text(encoding="utf-8")
RECIPES2 = (REFS / "fx-prompt-recipes-2.md").read_text(encoding="utf-8")
CHAIN = (REFS / "combat-logic-chain.md").read_text(encoding="utf-8")
CAMERA_LIB = (REFS / "combat-camera-library.md").read_text(encoding="utf-8")
HIGHSPEED = (REFS / "highspeed-combat.md").read_text(encoding="utf-8")
LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7,
      "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12, "十三": 13,
      "十四": 14, "十五": 15, "十六": 16, "十七": 17, "十八": 18}


def all_md():
    return {str(p.relative_to(ROOT)): p.read_text(encoding="utf-8")
            for p in sorted(ROOT.rglob("*.md"))}


def slug(title):
    return re.sub(r"[^\w\s-]", "", title.lower().strip()).replace(" ", "-")


class TestV541OnePassAudit(unittest.TestCase):
    def test_version_and_reference_count(self):
        self.assertIn('version: "5.4.2"', ENTRY)
        self.assertIn("- **v5.4.2（", README)
        self.assertIn("公开版（v5.4.2）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)

    def test_frame_freeze_single_duration(self):
        corpus = {p.name: p.read_text(encoding="utf-8") for p in REFS.glob("*.md")}
        for path, body in corpus.items():
            self.assertNotIn("0.25 秒抽帧定格", body, path)
        self.assertIn("0.15 秒抽帧定格", RECIPES)
        self.assertIn("0.15 秒抽帧定格", RECIPES2)
        self.assertIn("大招 0.25 秒以上局部凝滞属顿帧而非抽帧定格", RECIPES2)
        self.assertIn("抽帧定格固定 0.15 秒", RECIPES2)

    def test_stasis_deferral_propagation(self):
        for body in (CAMERA_LIB, HIGHSPEED, CHAIN):
            self.assertIn("凝滞属", body)
            self.assertIn("与[减速器配额](combat-density.md#减速器配额)分开算", body)

    def test_source_version_history_order(self):
        history = SOURCE.split("## 融合来源与署名")[0]
        pos = [history.find(v) for v in ("v5.3.11 完成", "v5.3.12 按同一写法层",
                                        "v5.4.0 对 WorkBuddy", "v5.4.1 完成")]
        self.assertTrue(all(p > 0 for p in pos), pos)
        self.assertEqual(pos, sorted(pos), pos)
        self.assertNotIn("第二套总控。v5.3.12", history)

    def test_all_script_help_exits_zero(self):
        scripts = sorted((ROOT / "scripts").glob("*.py"))
        self.assertEqual(len(scripts), 12)
        for script in scripts:
            r = subprocess.run([sys.executable, "-B", str(script), "--help"],
                               capture_output=True, text=True, timeout=20)
            self.assertEqual(r.returncode, 0, f"{script.name}: {r.stdout} {r.stderr}")

    def test_business_contact_parity(self):
        line = "- **商务邮箱**：`nuyoah5521@gmail.com`（来信标题请注明：`商业授权 - kling45-anime-director`）"
        self.assertIn(line, README)
        self.assertIn(line, SOURCE)

    def test_links_anchors_and_structure(self):
        corpus = all_md()
        broken, missing, dup_h, tbl_err, fences, gaps = [], [], [], [], [], []
        for path, body in corpus.items():
            p = ROOT / path
            for m in LINK.finditer(body):
                href = m.group(2).strip()
                if href.startswith(("http://", "https://", "mailto:")):
                    continue
                target, _, frag = href.partition("#")
                q = (p.parent / target).resolve() if target else p.resolve()
                if not q.is_file():
                    broken.append((path, href))
                    continue
                if frag and q.suffix == ".md":
                    titles = re.findall(r"(?m)^#+\s+(.+?)\s*$", q.read_text(encoding="utf-8"))
                    if frag not in {slug(t) for t in titles}:
                        missing.append((path, href))
            hs = [l.rstrip() for l in body.splitlines() if l.startswith("#")]
            for lvl in range(1, 5):
                same = [l for l in hs if re.match(r"^#{" + str(lvl) + r"}\s", l)]
                if len(same) != len(set(same)):
                    dup_h.append((path, lvl))
            lines = body.splitlines()
            i = 0
            while i < len(lines):
                if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(
                        r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
                    n = lines[i].count("|")
                    j = i + 2
                    while j < len(lines) and lines[j].strip().startswith("|"):
                        if lines[j].count("|") != n:
                            tbl_err.append((path, j + 1))
                        j += 1
                    i = j
                else:
                    i += 1
            if len([l for l in lines if l.strip().startswith("```")]) % 2:
                fences.append(path)
            nums = [CN.get(m.group(1), 0) for m in re.finditer(r"^## ([一二三四五六七八九十]+)、", body, re.M)]
            if nums and nums != list(range(1, len(nums) + 1)):
                gaps.append((path, nums))
        self.assertEqual(broken, [])
        self.assertEqual(missing, [])
        self.assertEqual(dup_h, [])
        self.assertEqual(tbl_err, [])
        self.assertEqual(fences, [])
        self.assertEqual(gaps, [])

    def test_entry_reachability(self):
        corpus = all_md()
        seen = {"SKILL.md"}
        todo = ["SKILL.md"]
        while todo:
            cur = todo.pop()
            for m in LINK.finditer(corpus[cur]):
                href = m.group(2).strip()
                if href.startswith(("http://", "https://", "mailto:")):
                    continue
                target = href.partition("#")[0]
                if not target:
                    continue
                resolved = (ROOT / cur).parent / target
                if resolved.is_file() and resolved.suffix == ".md":
                    rel = str(resolved.resolve().relative_to(ROOT.resolve()))
                    if rel not in seen:
                        seen.add(rel)
                        todo.append(rel)
        self.assertEqual(set(corpus) - seen, {"README.md", "SOURCE.md"})

    def test_no_yield_cycles(self):
        graph = collections.defaultdict(set)
        corpus = all_md()
        for path, body in corpus.items():
            if "边界让行" not in body:
                continue
            for line in body.splitlines():
                if line.startswith("|") and line.count("|") >= 4:
                    cells = [c.strip() for c in line.strip("|").split("|")]
                    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+\.md)", cells[1] + cells[2]):
                        tgt = m.group(2).partition("#")[0]
                        if tgt in corpus:
                            graph[path].add(tgt)
        cycles = []

        def dfs(u, stack, seen):
            for v in graph[u]:
                if v in stack:
                    cycles.append(stack[stack.index(v):] + [v])
                elif v not in seen:
                    dfs(v, stack + [v], seen | {v})

        for u in list(graph):
            dfs(u, [u], {u})
        self.assertEqual(cycles, [])


if __name__ == "__main__":
    unittest.main()
