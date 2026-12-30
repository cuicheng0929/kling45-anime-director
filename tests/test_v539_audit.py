"""Guard the v5.4.0 one-shot audit: blanket bans vs commission overrides, example execution."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCE = (ROOT / "SOURCE.md").read_text(encoding="utf-8")
REFS = ROOT / "references"
CHECK = ROOT / "scripts/check_kling45_anime_prompt.py"


def fenced(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    out = []
    i = 0
    while i < len(lines):
        m = re.match(r"^```([a-zA-Z0-9_-]*)\s*$", lines[i])
        if m:
            j = i + 1
            body = []
            while j < len(lines) and not lines[j].startswith("```"):
                body.append(lines[j])
                j += 1
            out.append((i + 1, m.group(1), "\n".join(body)))
            i = j + 1
        else:
            i += 1
    return out


class TestV539OneShotAudit(unittest.TestCase):
    def test_version_and_counts(self):
        self.assertIn('version: "5.4.1"', ENTRY)
        self.assertIn("- **v5.4.1（", README)
        self.assertIn("公开版（v5.4.1）", SOURCE)
        self.assertEqual(len(list(REFS.glob("*.md"))), 69)
        versions = set()
        for p in (ROOT / "tests").glob("test_*.py"):
            versions.update(re.findall(r'version: "([0-9.]+)"', p.read_text(encoding="utf-8")))
        self.assertEqual(versions, {"5.4.1"}, versions)

    def test_dismemberment_ban_scoped_by_damage_scale(self):
        neg = (REFS / "negative-constraints.md").read_text(encoding="utf-8")
        self.assertIn("无伤切磋、电影级非猎奇、明显但克制的伤害，或更高", neg)
        self.assertIn("无伤／低伤项目：禁止大量鲜血、开放性伤口、肢解与猎奇特写", neg)
        for name in ("combat-craft.md", "shot-transition-library.md"):
            txt = (REFS / name).read_text(encoding="utf-8")
            self.assertIn("无伤／低伤项目不写断肢与血腥特写", txt, name)
            self.assertIn("negative-constraints.md#38-伤害尺度与结尾", txt, name)
            self.assertIn("用户明确选择", txt, name)

    def test_onscreen_text_ban_defers_to_commission(self):
        neg = (REFS / "negative-constraints.md").read_text(encoding="utf-8")
        series = (REFS / "series-consistency.md").read_text(encoding="utf-8")
        self.assertIn("用户明确要求成片带字", neg)
        self.assertIn("没有标注图时可压成：禁止未要求的字幕", neg)
        self.assertIn("series-consistency.md#九边界让行连载", neg)
        self.assertIn("用户明确要生成带字画面时按委托", series)

    def test_all_json_blocks_valid(self):
        total = 0
        for p in ROOT.rglob("*.md"):
            for _, lang, body in fenced(p):
                if lang == "json":
                    total += 1
                    json.loads(body)
        self.assertGreaterEqual(total, 15)

    def test_documented_commands_have_no_exclusive_flag_combos(self):
        bad = []
        for p in ROOT.rglob("*.md"):
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if "check_kling45_anime_prompt.py" not in line:
                    continue
                m = re.search(r"--mode\s+(\w+)", line)
                mode = m.group(1) if m else "timed"
                if "--directed" in line and mode != "timed":
                    bad.append((p.name, i, "directed"))
                if any(x in line for x in ("--body-at", "--curve-at", "--trace-order")) and mode != "timed":
                    bad.append((p.name, i, "timed-only"))
                if "--trace" in line and mode == "bomb":
                    bad.append((p.name, i, "trace-bomb"))
                if "--preflight" in line and ("--fx-study" in line or "--deep-review" in line):
                    bad.append((p.name, i, "preflight"))
        self.assertEqual(bad, [])

    def test_documented_short_examples_execute(self):
        blocks = [b for b in fenced(REFS / "input-and-delivery.md") if b[1] == "text" and len(b[2]) < 400]
        picked = {}
        for ln, _, body in blocks:
            if "杯中的小月亮" in body:
                picked[ln] = ("bomb", 3)
            elif "蓝袖口贴着桥栏" in body:
                picked[ln] = ("causal", 6)
            elif "她已经拧下门把" in body:
                picked[ln] = ("story", 9)
        self.assertEqual(len(picked), 3)
        with tempfile.TemporaryDirectory() as d:
            for ln, (mode, dur) in picked.items():
                f = Path(d) / f"e{ln}.txt"
                f.write_text(dict((b[0], b[2]) for b in blocks)[ln], encoding="utf-8")
                r = subprocess.run(
                    [sys.executable, "-B", str(CHECK), str(f), "--mode", mode, "--duration", str(dur)],
                    capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, (ln, mode, r.stdout[:300], r.stderr[:300]))
                self.assertTrue(json.loads(r.stdout)["ok"], ln)

    def test_structured_json_example_passes_strict(self):
        bodies = [b for b in fenced(REFS / "prompt-templates-and-examples.md") if b[1] == "json"]
        self.assertEqual(len(bodies), 1)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "scene.json"
            f.write_text(bodies[0][2], encoding="utf-8")
            r = subprocess.run(
                [sys.executable, "-B", str(CHECK), str(f), "--mode", "json", "--strict", "--duration", "45"],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout[:400])
            self.assertTrue(json.loads(r.stdout)["ok"])


if __name__ == "__main__":
    unittest.main()
