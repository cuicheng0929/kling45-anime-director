"""Guard the v5.4.2 deep one-pass audit over angles not covered by earlier passes."""
import ast
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def all_md():
    return {str(p.relative_to(ROOT)): p.read_text(encoding="utf-8")
            for p in ROOT.rglob("*.md")}


class TestV542DeepAudit(unittest.TestCase):
    def test_current_version_genealogy(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        source = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
        self.assertIn('version: "5.4.3"', entry)
        self.assertIn("- **v5.4.2（", readme)
        self.assertIn("公开版（v5.4.3）", source)
        self.assertLess(readme.index("- **v5.4.2（"), readme.index("- **v5.4.1（"))
        self.assertIn("v5.4.1 完成", source)
        self.assertIn("v5.4.2 把", source)

    def test_lens_parameter_conflicts_resolved(self):
        lex = (ROOT / "references/fx-craft-lexicon.md").read_text(encoding="utf-8")
        self.assertNotIn("光圈全开", lex)
        self.assertIn("浅景深写成可见证据", lex)
        self.assertIn("不写光圈档位或毫米数", lex)
        self.assertIn("不新增焦段／光圈／物距字段", lex)
        rev = (ROOT / "references/video-reverse-analysis.md").read_text(encoding="utf-8")
        self.assertNotIn("| 不写焦段帧率 |", rev)
        self.assertIn("| 不凭空写焦段帧率 |", rev)
        self.assertIn("只有素材或可靠制作资料支持时才写参数", rev)

    def test_no_same_page_ban_vs_positive_lens_param(self):
        for path, body in all_md().items():
            codes = "\n".join(m.group(1) for m in re.finditer(r"```[^\n]*\n(.*?)```", body, re.S))
            for tok in ("光圈全开", "焦段", "物距", "24mm", "35mm", "T2.8"):
                ban = any(tok in l and re.search(r"不新增|不写|禁止|不得|不入正文|不压过", l)
                          for l in body.splitlines())
                if ban:
                    self.assertNotIn(tok, codes, path)

    def test_core_numeric_contracts_unchanged(self):
        md = all_md()
        recipes = md["references/fx-prompt-recipes.md"]
        recipes2 = md["references/fx-prompt-recipes-2.md"]
        craft = md["references/combat-craft.md"]
        self.assertIn("0.15 秒抽帧定格", recipes)
        self.assertIn("0.15 秒抽帧定格", recipes2)
        self.assertNotIn("0.25 秒抽帧定格", recipes2)
        self.assertIn("轻击约 0.1 秒、重击 0.15–0.2 秒、大招 0.25 秒以上", craft)
        self.assertIn("长震 0.3 秒", md["references/fx-prompt-recipes.md"])
        self.assertIn("蓄力四档", craft)
        self.assertIn("减速器配额", md["references/combat-density.md"])

    def test_json_blocks_and_timeline(self):
        md = all_md()
        total = 0
        for path, body in md.items():
            for m in re.finditer(r"```json\s*\n(.*?)```", body, re.S):
                d = json.loads(m.group(1))
                if isinstance(d, dict) and d.get("meta", {}).get("duration_seconds") == 45:
                    prev = 0
                    for s in d["shots"]:
                        a, b = (int(x) for x in re.match(r"(\d+)-(\d+)s", s["time"]).groups())
                        self.assertEqual(a, prev, path)
                        prev = b
                    total = prev
        self.assertEqual(total, 45)

    def test_script_flags_and_help(self):
        md = all_md()
        scripts = sorted((ROOT / "scripts").glob("*.py"))
        self.assertEqual(len(scripts), 12)
        for s in scripts:
            body = s.read_text(encoding="utf-8")
            ast.parse(body)
            for flag in set(re.findall(r'add_argument\(\s*["\'](--[a-z0-9-]+)', body)):
                self.assertTrue(any(flag in t for t in md.values()), f"{s.name}: {flag}")
            r = subprocess.run(["python3", "-B", str(s), "--help"],
                               capture_output=True, text=True, timeout=20)
            if "add_argument" in body:
                self.assertEqual(r.returncode, 0, s.name)

    def test_entry_metadata_and_enumerations(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        agent = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("name: kling45-anime-director", entry)
        self.assertIn("$kling45-anime-director", agent)
        self.assertIn("allow_implicit_invocation: true", agent)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("七种交付写法", readme)
        self.assertIn("四条工作路径", readme)
        self.assertIn("69 份按需加载", readme)
        self.assertNotIn("四条输入路径", entry)
        self.assertEqual(len(list((ROOT / "references").glob("*.md"))), 69)

    def test_structure_and_encoding(self):
        LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
        md = all_md()
        for path, body in md.items():
            self.assertFalse(body.startswith("\ufeff"), path)
            self.assertNotIn("\r\n", body, path)
            self.assertEqual(len([l for l in body.splitlines() if l.strip().startswith("```")]) % 2, 0, path)
            for m in LINK.finditer(body):
                href = m.group(2).strip()
                if href.startswith(("http://", "https://", "mailto:")):
                    continue
                p, _, frag = href.partition("#")
                q = (ROOT / path).parent / p if p else ROOT / path
                self.assertTrue(q.is_file(), f"{path}: {href}")
                if frag and q.suffix == ".md":
                    def slug(x):
                        return re.sub(r"[^\w\s-]", "", x.lower().strip()).replace(" ", "-")
                    titles = re.findall(r"(?m)^#+\s+(.+?)\s*$", q.read_text(encoding="utf-8"))
                    self.assertIn(frag, {slug(t) for t in titles}, f"{path}: {href}")
            lines = body.splitlines()
            i = 0
            while i < len(lines):
                if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
                    n = lines[i].count("|")
                    j = i + 2
                    while j < len(lines) and lines[j].strip().startswith("|"):
                        self.assertEqual(lines[j].count("|"), n, f"{path}:{j+1}")
                        j += 1
                    i = j
                else:
                    i += 1


if __name__ == "__main__":
    unittest.main()
