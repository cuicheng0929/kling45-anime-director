"""Guard the v5.1 effect-prompt recipes: coverage of the 14 clips and their boundaries."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENTRY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
PAGE = (ROOT / "references" / "fx-prompt-recipes.md").read_text(encoding="utf-8")


class FxPromptRecipes(unittest.TestCase):
    def test_module_is_routed_bounded_and_links_local(self):
        self.assertIn("references/fx-prompt-recipes.md", ENTRY)
        self.assertTrue(PAGE.startswith("# "), PAGE[:40])
        self.assertIn("不覆盖本包既有规则", PAGE)
        self.assertIn("特效提示词配方", ENTRY)
        for link in re.findall(r"\]\(([^)]+)\)", PAGE):
            target = (ROOT / "references" / link.split("#")[0]).resolve()
            self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), link)

    def test_impact_frame_has_three_strokes_and_hit_stop(self):
        for needle in ("形变", "曝光", "色彩", "拉伸", "挤压", "轮廓畸变",
                       "负片", "瞬时过曝", "Hit Stop", "0.1 秒起"):
            self.assertIn(needle, PAGE)

    def test_color_separation_is_graded_by_story_and_yields_to_single_main_light(self):
        for needle in ("黑白负片冲击", "色彩错位与荧光颗粒", "曝光色散与玻璃碎裂",
                       "一次只用一套", "默认不开", "主光一色"):
            self.assertIn(needle, PAGE)

    def test_shake_splits_into_short_and_long(self):
        self.assertIn("短震", PAGE)
        self.assertIn("2–4 帧", PAGE)
        self.assertIn("约 0.3 秒", PAGE)
        self.assertIn("由强转弱", PAGE)
        self.assertIn("二选一", PAGE)

    def test_lens_flare_keeps_subject_clear(self):
        for needle in ("横向拉伸", "不遮挡主体", "光线色彩分层", "0.15 秒"):
            self.assertIn(needle, PAGE)

    def test_particles_decay_and_stay_off_the_subject(self):
        for needle in ("环形波纹", "指数衰减", "边缘弥散", "不污染主体"):
            self.assertIn(needle, PAGE)

    def test_contact_and_light_interaction_terms(self):
        for needle in ("Contact Dynamics", "Lighting Interaction", "接触点", "受力方向",
                       "动量传递", "惯性反馈", "动态阴影"):
            self.assertIn(needle, PAGE)

    def test_emissive_layers_velocity_and_motion_blur(self):
        for needle in ("Emissive", "亮度基底分层", "高光锚定", "法师", "射手", "剑修",
                       "Motion Blur", "Velocity", "随运动距离衰减"):
            self.assertIn(needle, PAGE)

    def test_magic_circle_and_element_residue(self):
        for needle in ("空间分层", "浅浮雕", "浮纹", "倒影", "负面词",
                       "余晖滞留", "分层衰减", "热浪", "分支跳跃"):
            self.assertIn(needle, PAGE)

    def test_time_remapping_and_layer_vfx_keep_the_two_layerings_apart(self):
        for needle in ("Time Remapping", "Layer VFX", "空间分层", "时间分层"):
            self.assertIn(needle, PAGE)

    def test_explosion_triad(self):
        for needle in ("闪白", "冲击波", "震屏", "掀飞"):
            self.assertIn(needle, PAGE)

    def test_wuxia_moves_are_concrete(self):
        for needle in ("足尖点水", "腰胯先转", "半透明稀薄剑气"):
            self.assertIn(needle, PAGE)

    def test_white_flash_and_frame_hold_yield_to_combat_rules(self):
        self.assertIn("白闪默认留给三级", PAGE)
        self.assertIn("抽帧定格与顿帧同源", PAGE)
        self.assertIn("不占配额", PAGE)

    def test_six_segment_recipe_maps_to_existing_formats(self):
        self.assertIn("打斗六段式", PAGE)
        self.assertIn("不另立格式", PAGE)

    def test_levels_quotas_and_freeze_order_follow_combat_rules(self):
        for needle in ("一级命中只做单帧硬直与轻震", "三级给连续数帧白闪",
                       "色彩分离默认不开", "黑白闪", "余波内落回",
                       "同镜变速坡道不另计", "顿帧那一拍机位纹丝不动"):
            self.assertIn(needle, PAGE)
        self.assertNotIn("破防", PAGE)
        self.assertNotIn("三笔齐", PAGE)

    def test_recipe_terms_align_with_lexicon_and_nine_sections(self):
        for needle in ("三笔按等级取用", "纯黑白正反交替反转冲击帧", "画面边缘冲击色散分离",
                       "整幅错位", "材质棱镜色散", "受击高频画框震颤",
                       "写进 09 负面约束", "默认弱化血腥", "画面笔", "配方五问", "玄幻 B 档"):
            self.assertIn(needle, PAGE)
        self.assertNotIn("## 出稿五问", PAGE)
        craft = (ROOT / "references" / "combat-craft.md").read_text(encoding="utf-8")
        for needle in ("锤帧", "Hit Stop", "末拍“不立刻恢复”是余势"):
            self.assertIn(needle, craft)


if __name__ == "__main__":
    unittest.main()
