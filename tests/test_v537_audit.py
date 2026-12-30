"""Guard the v5.4.0 one-pass deep audit: negative-ban exemptions, eval model names, CLI coverage."""

import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
REFS = ROOT / "references"


class TestV537DeepAudit(unittest.TestCase):
    def test_version_and_release_notes(self):
        self.assertIn('version: "5.4.1"', ENTRY)
        self.assertIn("- **v5.4.1（", README)
        self.assertIn("公开版（v5.4.1）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)

    def test_eval_input_table_uses_defined_model_names(self):
        evals = (ROOT / "evals" / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("HappyWan", evals)
        self.assertIn("HappyHorse 1.0、Wan 3.0", evals)
        adapters = (REFS / "model-adapters.md").read_text(encoding="utf-8")
        for name in ("HappyHorse 1.0", "Wan 3.0"):
            self.assertIn(name, adapters)

    def test_slow_motion_ban_defers_to_style_signature(self):
        neg = (REFS / "negative-constraints.md").read_text(encoding="utf-8")
        density = (REFS / "combat-density.md").read_text(encoding="utf-8")
        self.assertIn("禁止无因的长时间慢动作", neg)
        self.assertIn("风格签名的慢动作与频闪按", neg)
        self.assertIn("风格签名按风格保留并在 05/07 注明，不受配额限制", neg)
        self.assertIn("风格签名的慢动作", density)
        self.assertIn("不受此配额限制", density)

    def test_flat_shading_ban_defers_to_drawing_style(self):
        neg = (REFS / "negative-constraints.md").read_text(encoding="utf-8")
        lex = (REFS / "nuclear-lexicon-2d-25d.md").read_text(encoding="utf-8")
        self.assertNotIn("塑料材质、扁平光影", neg)
        self.assertIn("无来源的廉价平面光影", neg)
        self.assertIn("平涂、无影平涂与赛璐璐硬边分层", neg)
        self.assertIn("无影平涂", lex)

    def test_appearance_ban_defers_to_state_variants(self):
        neg = (REFS / "negative-constraints.md").read_text(encoding="utf-8")
        series = (REFS / "series-consistency.md").read_text(encoding="utf-8")
        self.assertIn("禁止无因或脱离设定的换脸", neg)
        self.assertIn("状态变体、换装、战损与变身形态", neg)
        self.assertIn("只拦无因或脱离设定的漂移", neg)
        self.assertIn("series-consistency.md#二状态变体新资产", neg)
        self.assertIn("换装、湿透、战损、夜化、破损各建一条", series)

    def test_all_documented_script_commands_match_target_flags(self):
        def flags_of(path):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            out = set()
            for n in ast.walk(tree):
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument":
                    for a in n.args:
                        if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.startswith("--"):
                            out.add(a.value)
            return out
        for p in sorted(ROOT.rglob("*.md")):
            for m in re.finditer(r"python3(?:\s+-[A-Za-z]+)*\s+scripts/([a-z_]+\.py)([^\n`]*)", p.read_text(encoding="utf-8")):
                script, rest = m.group(1), m.group(2)
                known = flags_of(ROOT / "scripts" / script)
                for flag in set(re.findall(r"--[a-z][a-z0-9-]+", rest)):
                    self.assertIn(flag, known, f"{p.name}: {script} {flag}")

    def test_shared_version_marker(self):
        versions = set()
        for p in (ROOT / "tests").glob("test_*.py"):
            versions.update(re.findall(r'version: "([0-9.]+)"', p.read_text(encoding="utf-8")))
        self.assertEqual(versions, {"5.4.1"}, versions)


if __name__ == "__main__":
    unittest.main()
