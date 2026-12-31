"""常驻一次性全角度审计：把所有历史与扩展冲突维度固化进回归门禁，避免分轮补查。"""
import collections
import json
import re
import subprocess
import sys
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / 'references'
MD = {str(p.relative_to(ROOT)): p.read_text(encoding='utf-8') for p in sorted(ROOT.rglob('*.md'))}
PYF = {str(p.relative_to(ROOT)): p.read_text(encoding='utf-8') for p in sorted(ROOT.rglob('*.py'))}
ENTRY, README, SOURCE = MD['SKILL.md'], MD['README.md'], MD['SOURCE.md']
CHAIN, CRAFT, CONT = MD['references/combat-logic-chain.md'], MD['references/combat-craft.md'], MD['references/fx-prompt-recipes-2.md']
LINK = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')
FENCE = re.compile(r'```[^\n]*\n(.*?)```', re.S)
BAN = re.compile(r'不写|不新增|不引入|不设|禁止|不得|不允许|严禁|不入正文|不压过|不凭空写')
PARAM_TOKS = ('焦段', '光圈', '物距', '24mm', '35mm', 'T2.8', 'f/1.4', 'fps', 'RGB色散', '广角畸变', '鱼眼', '120帧')
PLATFORM_TOKS = ('Seedance', 'MiniMax', 'H3', 'Agnes', 'HappyHorse', 'Wan 3.0')
VERSION = '5.4.4'


def slug(t):
    return re.sub(r'[^\w\s-]', '', t.lower().strip()).replace(' ', '-')


def norm_slug(t):
    t = unicodedata.normalize('NFKC', t).lower().strip()
    return re.sub(r'\s+', '-', re.sub(r'[^\w\s-]', '', t))


def excl_history(path, body):
    if path == 'README.md':
        return '\n'.join(l for l in body.splitlines() if not l.startswith('- **v'))
    return body


class TestAllAngleAudit(unittest.TestCase):
    # ---------- A 版本谱系与计数 ----------
    def test_A_version_genealogy_and_counts(self):
        self.assertEqual(set(re.findall(r'version: "(\d+\.\d+\.\d+)"', '\n'.join(MD.values()))), {VERSION})
        self.assertIn(f'- **v{VERSION}（', README)
        self.assertIn(f'公开版（v{VERSION}）', SOURCE)
        rv = [float(m) for m in re.findall(r'- \*\*v(\d+\.\d+)\（', README)]
        self.assertEqual(rv, sorted(rv, reverse=True))
        sv = [tuple(map(int, t.split('.'))) for t in re.findall(r'v(\d+\.\d+\.\d+)\s*(?:完成|把|按)', SOURCE)]
        self.assertEqual(sv, sorted(sv))
        self.assertEqual(len(list(REFS.glob('*.md'))), 69)
        self.assertEqual(len(list((ROOT / 'scripts').glob('*.py'))), 12)
        for path, body in MD.items():
            src = excl_history(path, body)
            if path == 'SOURCE.md':
                src = '\n'.join(l for l in src.splitlines() if not re.search(r'v5\.3\.0|v5\.4\.0', l))
            for m in re.finditer(r'(\d+)\s*份(?:按需)?参考', src):
                self.assertEqual(int(m.group(1)), 69, (path, m.group(0)))
        asserted = set()
        for p in (ROOT / 'tests').glob('*.py'):
            s = p.read_text(encoding='utf-8')
            asserted.update(re.findall(r'version: "(\d+\.\d+\.\d+)"', s))
            asserted.update(re.findall(r'公开版（v(\d+\.\d+\.\d+)）', s))
        self.assertEqual(asserted, {VERSION})

    # ---------- B 结构 / 链接 / 锚点语义 / 编码 / 格式 ----------
    def test_B_links_anchors_routes_and_reachability(self):
        targets = collections.defaultdict(set)
        headings = collections.defaultdict(list)
        for path, body in MD.items():
            p = ROOT / path
            raw = p.read_bytes()
            self.assertNotIn(b'\xef\xbb\xbf', raw, path)
            self.assertNotIn(b'\r\n', raw, path)
            self.assertNotIn(b'\x00', raw, path)
            titles = re.findall(r'(?m)^#+\s+(.+?)\s*$', body)
            for t in titles:
                headings[t].append(path)
            for txt, href in LINK.findall(body):
                txt, href = txt.strip(), href.strip()
                if href.startswith(('http://', 'https://', 'mailto:')):
                    continue
                target, _, frag = href.partition('#')
                q = (p.parent / target).resolve() if target else p.resolve()
                self.assertTrue(q.is_file(), (path, href))
                if frag and q.suffix == '.md':
                    qt = re.findall(r'(?m)^#+\s+(.+?)\s*$', q.read_text(encoding='utf-8'))
                    self.assertTrue(frag in {slug(t) for t in qt} or frag in {norm_slug(t) for t in qt}, (path, href))
                    matched = [t for t in qt if slug(t) == frag or norm_slug(t) == frag]
                    title = matched[0] if matched else ''
                    # 配额名链接必须与目标标题主题一致
                    if title and txt.endswith('配额'):
                        self.assertIn(txt[:-2], title, (path, txt, href, title))
                targets[txt].add(str(q.resolve()))
            hs = [l.rstrip() for l in body.splitlines() if l.startswith('#')]
            for lvl in range(1, 5):
                same = [l for l in hs if re.match(r'^#{' + str(lvl) + r'}\s', l)]
                self.assertEqual(len(same), len(set(same)), (path, lvl))
            lines = body.splitlines()
            i = 0
            while i < len(lines):
                if lines[i].strip().startswith('|') and i + 1 < len(lines) and re.match(r'^\s*\|[\s:|-]+\|\s*$', lines[i + 1]):
                    n = lines[i].count('|')
                    j = i + 2
                    while j < len(lines) and lines[j].strip().startswith('|'):
                        self.assertEqual(lines[j].count('|'), n, (path, j + 1))
                        j += 1
                    i = j
                else:
                    i += 1
            self.assertEqual(len([l for l in lines if l.strip().startswith('```')]) % 2, 0, path)
            nums = [{'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10,
                     '十一':11,'十二':12,'十三':13,'十四':14,'十五':15,'十六':16,'十七':17,'十八':18}.get(m.group(1), 0)
                    for m in re.finditer(r'^## ([一二三四五六七八九十]+)、', body, re.M)]
            if nums:
                self.assertEqual(nums, list(range(1, len(nums) + 1)), path)
        for txt, tgts in targets.items():
            self.assertEqual(len(tgts), 1, (txt, tgts))
        reachable, queue = {'SKILL.md'}, ['SKILL.md']
        while queue:
            cur = queue.pop()
            for _, href in LINK.findall(MD.get(cur, '')):
                if href.startswith(('http', 'mailto')):
                    continue
                tgt = (ROOT / cur).parent / href.partition('#')[0]
                if tgt.is_file():
                    rel = str(tgt.resolve().relative_to(ROOT))
                    if rel not in reachable:
                        reachable.add(rel)
                        queue.append(rel)
        for p in REFS.glob('*.md'):
            self.assertIn(f'references/{p.name}', reachable, p.name)
        # 跨文件同标题不过度扩散
        for t, ps in headings.items():
            if re.search(r'配额|分级|三问|边界让行', t):
                self.assertLessEqual(len(set(ps)), 6, t)
        for path, body in MD.items():
            for m in re.finditer(r'```json[^\n]*\n(.*?)```', body, re.S):
                json.loads(m.group(1))

    def test_B_format_unicode_and_encoding_hygiene(self):
        for path, body in MD.items():
            for i, line in enumerate(body.splitlines(), 1):
                self.assertFalse(re.match(r'^#+\s*$', line), (path, i))
                self.assertEqual(line.count('**') % 2, 0, (path, i))
                self.assertEqual(line.count('`') % 2, 0 if not line.strip().startswith('```') else 1, (path, i))
                self.assertEqual(line, line.rstrip(), (path, i))
                for ch in line:
                    self.assertNotIn(unicodedata.category(ch), ('Cf', 'Cc'), (path, i, repr(ch)))
        for p in list(ROOT.rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix in ('.md', '.py', '.yml', '.yaml'):
                self.assertTrue(p.read_bytes().endswith(b'\n'), str(p))

    # ---------- C 数值契约 ----------
    def test_C_numeric_contracts_and_zero_new_thresholds(self):
        themes = {
            '抽帧定格': r'(\d+(?:\.\d+)?)\s*秒抽帧定格',
            '长震': r'长震\s*(\d+(?:\.\d+)?)\s*秒',
            '凝滞': r'凝滞全场最多\s*(\d+)\s*处',
            '黑白闪': r'黑白闪[^\n]{0,20}?(\d+)\s*次',
            '减速器': r'减速器[^\n]{0,30}?(\d+)\s*次',
            '短震': r'短震\s*(\d+(?:\.\d+)?)\s*秒',
        }
        for theme, pat in themes.items():
            vals = collections.defaultdict(list)
            for path, body in MD.items():
                for m in re.finditer(pat, excl_history(path, body)):
                    vals[m.group(1)].append(path)
            self.assertLessEqual(len(vals), 1, (theme, dict(vals)))
        new_sections = (
            CHAIN.split('## 十一、打击感三问与题材分镜链样例')[1].split('## 十二、边界让行')[0],
            CONT.split('## 十五、涂抹帧与板野马戏写法核对')[1].split('## 十六、边界让行')[0],
            CRAFT.split('### 衬托力量感的六种视觉表现')[1].split('## 八、四维轮换')[0],
        )
        for idx, sec in enumerate(new_sections):
            self.assertFalse(re.findall(r'\d+(?:\.\d+)?\s*秒', sec), idx)
            self.assertFalse(re.search(r'\b\d+\s*次\b', sec), idx)
        self.assertIn('不把「一句话」当成字数上限或必填句式', CHAIN)
        self.assertIn('不设层数上限', CRAFT)

    # ---------- D 规则冲突 / 禁令 / 让行 ----------
    def test_D_bans_deferrals_and_single_source(self):
        for path, body in MD.items():
            codes = '\n'.join(m.group(1) for m in FENCE.finditer(body))
            for tok in PARAM_TOKS + PLATFORM_TOKS:
                banned = any(tok in l and BAN.search(l) for l in body.splitlines())
                if banned:
                    self.assertNotIn(tok, codes, (path, tok))
                pos = [l.strip() for l in body.splitlines()
                       if tok in l and not BAN.search(l) and '让行' not in l and '按既有' not in l
                       and not l.strip().startswith('|')
                       and not re.search(r'支持时才写|保留未知|inferred|unknown', l)]
                if banned and pos and path in ('references/combat-logic-chain.md', 'references/fx-prompt-recipes-2.md',
                                               'references/fx-craft-lexicon.md', 'references/video-reverse-analysis.md'):
                    self.fail((path, tok, pos[:2]))
        # 语义碰撞矩阵
        for body, a, b in [
            (CHAIN, '黑白冲击帧', '黑白闪'), (CHAIN, '赤焰与青色剑气', '主光一色'),
            (CONT, '收刀瞬间叠一层冲击帧', '一次停滞只用一种'), (CONT, '短震与长震二选一', '收刀瞬间叠一层冲击帧'),
            (CONT, '主开关', '不新增帧数'), (CHAIN, '一句话五要素', '80% 放权'),
            (CRAFT, '衬托力量感的六种视觉表现', '减速器配额'), (CRAFT, '衬托力量感的六种视觉表现', '一次停滞只用一种'),
            (CRAFT, '衬托力量感的六种视觉表现', '不强制血腥'),
        ]:
            self.assertIn(a, body)
            self.assertIn(b, body)
        # 让行图无环
        graph = collections.defaultdict(set)
        for path, body in MD.items():
            if path.startswith('references/') and '边界让行' in body:
                src = path.replace('references/', '').replace('.md', '')
                m = re.search(r'(?m)^## .*边界让行.*$', body)
                sec = body[m.end():] if m else ''
                for line in sec.splitlines():
                    if not line.strip().startswith('|'):
                        continue
                    cells = [c.strip() for c in line.strip().strip('|').split('|')]
                    if len(cells) < 3:
                        continue
                    how = cells[2]  # 只取「怎么让行」列，并排除「见X」这类分工互引
                    for txt, href in re.findall(r'\[([^\]]+)\]\(([^)]+)\)', how):
                        pre = how[:how.find('[' + txt + '](')][-4:]
                        if re.search(r'见|参见|与', pre):
                            continue
                        tgt = href.partition('#')[0].replace('.md', '')
                        if tgt and tgt != src and tgt in {p.stem for p in REFS.glob('*.md')}:
                            graph[src].add(tgt)
        color = {}
        def dfs(u, stack):
            color[u] = 1
            for v in graph.get(u, ()):
                if color.get(v) == 1:
                    self.fail(f'deferral cycle: {stack[stack.index(v):] + [v]}')
                elif not color.get(v):
                    dfs(v, stack + [v])
            color[u] = 2
        for u in list(graph):
            if not color.get(u):
                dfs(u, [u])
        # 显式优先级声明无对立环（可选工具层一律让行既有规则与委托）
        self.assertIn('与既有规则、用户委托冲突时，以既有规则和委托为准', ENTRY)
        # 代码块无引流词、无同页被禁参数
        promo = re.compile(r'点赞|关注|私信|加群|5000多积分|整理成文档')
        for path, body in MD.items():
            for m in FENCE.finditer(body):
                self.assertIsNone(promo.search(m.group(1)), path)
                for tok in PARAM_TOKS:
                    if any(tok in l and BAN.search(l) for l in body.splitlines()):
                        self.assertNotIn(tok, m.group(1), (path, tok))
        # 术语单点定义
        term_defs = collections.defaultdict(lambda: collections.defaultdict(set))
        for path, body in MD.items():
            for term, desc in re.findall(r'\*\*([^*]{2,14})\*\*[：:]\s*([^\n。；]{6,60})', excl_history(path, body)):
                term_defs[term.strip()][desc.strip()].add(path)
        for term, desc_map in term_defs.items():
            if len(desc_map) > 1:
                for paths in desc_map.values():
                    self.assertFalse(len(paths) > 1, (term, desc_map))

    # ---------- E 脚本 / CLI / 评测 / CI ----------
    def test_E_scripts_cli_and_config(self):
        known = set()
        for s in sorted((ROOT / 'scripts').glob('*.py')):
            compile(s.read_text(encoding='utf-8'), str(s), 'exec')
            r = subprocess.run([sys.executable, '-B', str(s), '--help'], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, s.name)
            known.update(re.findall(r'(--[a-z0-9][a-z0-9-]*)', r.stdout))
        mj = {'--ar','--at','--cref','--cue','--early','--late','--oref','--out','--quality','--seed','--source',
              '--v','--raw','--iw','--ih','--sref','--sw','--style','--no','--stylize','--chaos','--weird','--tile'}
        unknown = set(re.findall(r'--[a-z0-9][a-z0-9-]*', '\n'.join(MD.values()))) - known - mj
        self.assertEqual(unknown, set())
        for cfg in ('agents/openai.yaml', '.github/workflows/ci.yml'):
            text = (ROOT / cfg).read_text(encoding='utf-8')
            for m in re.finditer(r'(?:references/|scripts/|evals/|tests/)[A-Za-z0-9_.-]+\.(?:md|py)', text):
                self.assertTrue((ROOT / m.group(0)).is_file(), (cfg, m.group(0)))
        for p in sorted((ROOT / 'evals').glob('*.md')):
            for _, href in LINK.findall(p.read_text(encoding='utf-8')):
                if href.startswith(('http', 'mailto')):
                    continue
                self.assertTrue((p.parent / href.partition('#')[0]).is_file(), (p.name, href))

    # ---------- F 署名 / 分发 / 卫生 ----------
    def test_F_attribution_distribution_and_hygiene(self):
        for tok in ('Original Author: TomAI', 'nuyoah5521@gmail.com', 'C01nuyoah',
                    '来信标题请注明', '补充第 34 段（v5.4.4 吸收'):
            self.assertTrue(tok in SOURCE or tok in README, tok)
        for tok in ('C01nuyoah', 'nuyoah5521@gmail.com', '来信标题请注明'):
            self.assertEqual(tok in README, tok in SOURCE, tok)
        junk = [str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.name == '__pycache__' or p.suffix == '.pyc']
        self.assertEqual(junk, [])
        for path, body in PYF.items():
            if path.startswith('tests/'):
                ms = re.findall(r'^\s*def (test_\w+)', body, re.M)
                self.assertEqual(len(ms), len(set(ms)), path)

    # ---------- G 内容映射 / 枚举 / 新增内容 ----------
    def test_G_annex_enumerations_and_v544_content(self):
        for tok in ('| 29 | Smear Frame 涂抹帧 |', '| 30 | Itano Circus 板野马戏运镜 |',
                    '| 31 | 雪山武侠打斗分镜链 |', '| 32 | 仙侠双女主打斗分镜链 |',
                    '| 33 | 打击感三原则', '## 十五、涂抹帧与板野马戏写法核对',
                    '## 十一、打击感三问与题材分镜链样例', '## 十六、边界让行（续配方）',
                    '## 十二、边界让行（逻辑链）'):
            self.assertTrue(tok in CONT or tok in CHAIN, tok)
        snow = CHAIN.split('### 雪山武侠双色对撞分镜链')[1].split('### 仙侠双女高机动分镜链')[0]
        xian = CHAIN.split('### 仙侠双女高机动分镜链')[1].split('## 十二、边界让行')[0]
        self.assertEqual(len(re.findall(r'^\| \d+ \|', snow, re.M)), 14)
        self.assertEqual(len(re.findall(r'^\| \d+ \|', xian, re.M)), 13)
        step14 = re.search(r'\| 步 \|.*?(?=\n\n)', CHAIN, re.S).group(0)
        self.assertEqual(len(re.findall(r'^\| \d+ \|', step14, re.M)), 14)
        six = CRAFT.split('### 衬托力量感的六种视觉表现')[1].split('## 八、四维轮换')[0]
        self.assertEqual(len(re.findall(r'^\|\s*0[1-6]\s', six, re.M)), 6)
        for tok in ('前 28 段合计 33 段', '补充 5 段（v5.4.3 吸收', '补充第 34 段（v5.4.4 吸收'):
            self.assertIn(tok, SOURCE)
        for tok in ('01 力量蓄积', '02 高速运动', '03 接触爆发', '04 环境反馈',
                    '05 延迟破坏', '06 人物反应', '速度看空气形变、力量看环境破坏、压迫感看对手反应',
                    '一句话五要素与反例对照', '色彩（紫电）', '破坏反馈（巨石被卷进）'):
            self.assertTrue(tok in CRAFT or tok in CHAIN, tok)
        self.assertIn('一句话五要素', ENTRY)
        self.assertIn('衬托力量感的六种视觉表现', ENTRY)
        for path, body in MD.items():
            self.assertFalse(re.search(r'可灵4\.5|KL\s+4\.5', excl_history(path, body)), path)


if __name__ == '__main__':
    unittest.main()
