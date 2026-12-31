"""Guard the v5.3.2 implementation & semantics audit: CLI contract, examples, counts, defaults."""

import glob
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
MJ_PARAMS = {"--ar", "--cref", "--oref", "--quality", "--raw"}
BUILTIN_FLAGS = {"--help"}


def _defined_flags():
    flags = set()
    for p in (ROOT / "scripts").glob("*.py"):
        s = p.read_text(encoding="utf-8")
        flags |= set(re.findall(r'add_argument\(\s*["\'](--[a-z][a-z0-9-]*)', s))
        flags |= set(re.findall(r'["\'](--[a-z][a-z0-9-]*)["\']\s*,', s))
    return flags


class TestV532ImplementationAudit(unittest.TestCase):
    def test_version_and_counts(self):
        self.assertIn('version: "5.4.4"', ENTRY)
        self.assertIn("v5.4.4", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("公开版（v5.4.4）", (ROOT / "SOURCE.md").read_text(encoding="utf-8"))
        self.assertEqual(len(list((ROOT / "references").glob("*.md"))), 69)
        styles = (ROOT / "references/style-porting.md").read_text(encoding="utf-8")
        self.assertIn("## 风格库总目（84 式）", styles)
        self.assertEqual(sum(1 for l in styles.splitlines() if l.startswith("- **") and "｜" in l), 84)
        paradigms = (ROOT / "references/director-paradigms.md").read_text(encoding="utf-8")
        self.assertIn("十四个范式家族", paradigms)

    def test_all_document_cli_flags_defined(self):
        defined = _defined_flags()
        unknown = set()
        for p in ROOT.glob("**/*.md"):
            for flag in re.findall(r"--[a-z][a-z0-9-]+", p.read_text(encoding="utf-8")):
                if flag not in defined and flag not in MJ_PARAMS and flag not in BUILTIN_FLAGS:
                    unknown.add((str(p.relative_to(ROOT)), flag))
        self.assertEqual(unknown, set())

    def test_input_default_includes_text(self):
        for name in ["anti-ai-texture.md", "combat-density.md", "input-and-delivery.md"]:
            self.assertRegex((ROOT / "references" / name).read_text(encoding="utf-8"),
                             r"文本或首尾[帧图]")
        text = (ROOT / "references/anti-ai-texture.md").read_text(encoding="utf-8")
        self.assertNotIn("默认入口只认首尾帧", text)
        self.assertNotIn("只认首尾帧", text)

    def test_eight_negative_groups_consistent(self):
        neg = (ROOT / "references/negative-constraints.md").read_text(encoding="utf-8")
        groups = re.findall(r"^### 3\.([1-8]) ", neg, re.M)
        self.assertEqual(groups, ["1", "2", "3", "4", "5", "6", "7", "8"])
        self.assertIn("八组", ENTRY)
        self.assertIn("画面污染", ENTRY)
        self.assertIn("八组风险词库", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertNotIn("七组风险词库", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_zero_third_party_imports_and_py310_compat(self):
        import ast
        std = set(sys.stdlib_module_names)
        third = set()
        for p in list((ROOT / "scripts").glob("*.py")) + list((ROOT / "tests").glob("*.py")):
            tree = ast.parse(p.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for a in node.names:
                        third.add(a.name.split(".")[0])
                elif isinstance(node, ast.ImportFrom) and node.module:
                    third.add(node.module.split(".")[0])
        local = {p.stem for p in (ROOT / "scripts").glob("*.py")} | \
                {p.stem for p in (ROOT / "tests").glob("*.py")}
        self.assertEqual(third - std - local, set())

    def test_blindtest_example_passes_deep_review(self):
        source = (ROOT / "evals/combat-lint.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```(?:text|json)\n(.*?)\n```", source, re.S)
        self.assertGreaterEqual(len(blocks), 3)
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for i, body in enumerate(blocks[:3]):
                p = Path(d) / f"sample_{i}.txt"
                p.write_text(body, encoding="utf-8")
                paths.append(str(p))
            cmd = [
                sys.executable, "-B", str(ROOT / "scripts/check_kling45_anime_prompt.py"),
                paths[0], "--mode", "timed", "--directed", "--input-mode", "text",
                "--duration", "6", "--combat", "--deep-review",
                "--brief", paths[1], "--object-review", paths[2],
            ]
            r = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, (r.stdout, r.stderr))

    def test_no_pycache_in_source_tree(self):
        self.assertEqual(list(ROOT.glob("**/__pycache__")), [])
        self.assertEqual(list(ROOT.glob("**/*.pyc")), [])


if __name__ == "__main__":
    unittest.main()
