"""
================================================================================
E2E Acceptance Test Suite: RPG Weapon Sprites, Previews, & Verification Gate
================================================================================
Scope:
- 10 Weapon Sprites (64x64 RGBA): 5 Daggers, 5 Wands
- 10 Previews (256x256 RGBA): 4x Nearest-Neighbor Scaled
- Standalone CLI Verification Tool: verify_assets.py

Test Tiers:
- Tier 1: Feature Coverage (existence, 64x64 dimensions, RGBA mode, active pixel mass)
- Tier 2: Boundary & Corner Cases (perimeter transparency, binary alpha, bounding box, centering)
- Tier 3: Cross-Feature Combinations & Scaling Fidelity (preview geometry, 4x tensor block uniformity, distinctness)
- Tier 4: Real-World Scenarios (atlas packing, progression color grading, inventory rendering, CI script execution)

Execution:
  python -m unittest test_assets.py
  (Set STRICT_E2E=1 in environment to fail immediately on missing assets instead of graceful skip)
================================================================================
"""

import os
import sys
import subprocess
import unittest
import numpy as np
from PIL import Image

# Determine canonical workspace root
WORKSPACE = os.path.dirname(os.path.abspath(__file__))
STRICT_E2E = os.environ.get("STRICT_E2E", "0").strip() in ("1", "true", "True")

# Canonical weapon definitions: (Base Name, Display Name, Category, Material/Theme)
DAGGER_SPECS = [
    ("bronze_dagger", "Bronze Dagger", "Dagger", "Bronze Alloy / Leather"),
    ("steel_dagger", "Steel Dagger", "Dagger", "Silver Steel / Balanced Guard"),
    ("adamantium_dagger", "Adamantium Dagger", "Dagger", "Dark Teal / Indestructible Cyan"),
    ("runic_dagger", "Runic Dagger", "Dagger", "Enchanted Silver / Sapphire Runes"),
    ("draconic_dagger", "Draconic Dagger", "Dagger", "Obsidian & Molten Crimson / Dragon Core"),
]

WAND_SPECS = [
    ("apprentice_wand", "Apprentice Wood Wand", "Wand", "Carved Natural Oak / Focus Tip"),
    ("arcane_wand", "Arcane Wand", "Wand", "Polished Ebony / Amethyst Orb"),
    ("frost_wand", "Frost Wand", "Wand", "Glacial Ice / Frost Spire"),
    ("runic_wand", "Runic Wand", "Wand", "Sacred Silver / Sapphire Glyph Spiral"),
    ("draconic_wand", "Draconic Wand", "Wand", "Dragon Horn / Flaming Eye"),
]

ALL_SPECS = DAGGER_SPECS + WAND_SPECS


def get_sprite_path(base_name: str) -> str:
    return os.path.join(WORKSPACE, f"{base_name}_64x64.png")


def get_preview_path(base_name: str) -> str:
    return os.path.join(WORKSPACE, f"{base_name}_64x64_preview_256.png")


def check_or_skip_asset(test_case: unittest.TestCase, path: str, name: str) -> None:
    """Helper to assert file existence or skip gracefully if still in development."""
    if not os.path.isfile(path):
        msg = f"Asset file '{os.path.basename(path)}' ({name}) is not present on disk."
        if STRICT_E2E:
            test_case.fail(f"[STRICT_E2E] {msg}")
        else:
            test_case.skipTest(f"{msg} (Pending generation by concurrent worker; set STRICT_E2E=1 to fail)")


# ==============================================================================
# TIER 1: Feature Coverage
# ==============================================================================
class TestTier1FeatureCoverage(unittest.TestCase):
    """
    Tier 1 tests verify fundamental feature coverage for each of the 10 weapon sprites:
    - Sprite file exists on disk with canonical name
    - Valid PNG image format
    - Exact 64x64 pixel dimensions
    - RGBA color mode
    - Active pixel mass (non-zero alpha count within expected bounds [150, 800])
    """

    def _verify_sprite_feature(self, base_name: str, display_name: str):
        path = get_sprite_path(base_name)
        check_or_skip_asset(self, path, display_name)

        with Image.open(path) as img:
            self.assertEqual(
                img.format, "PNG",
                f"{display_name} ({base_name}): Expected image format 'PNG', got '{img.format}'"
            )
            self.assertEqual(
                img.size, (64, 64),
                f"{display_name} ({base_name}): Expected dimensions (64, 64), got {img.size}"
            )
            self.assertEqual(
                img.mode, "RGBA",
                f"{display_name} ({base_name}): Expected color mode 'RGBA', got '{img.mode}'"
            )

            arr = np.array(img)
            active_count = int(np.count_nonzero(arr[..., 3] > 0))
            self.assertGreaterEqual(
                active_count, 150,
                f"{display_name} ({base_name}): Active pixel count ({active_count}) below minimum threshold of 150"
            )
            self.assertLessEqual(
                active_count, 800,
                f"{display_name} ({base_name}): Active pixel count ({active_count}) exceeds maximum threshold of 800"
            )

    # 5 Dagger Feature Coverage Tests
    def test_dagger_01_bronze_feature_coverage(self):
        self._verify_sprite_feature("bronze_dagger", "Bronze Dagger")

    def test_dagger_02_steel_feature_coverage(self):
        self._verify_sprite_feature("steel_dagger", "Steel Dagger")

    def test_dagger_03_adamantium_feature_coverage(self):
        self._verify_sprite_feature("adamantium_dagger", "Adamantium Dagger")

    def test_dagger_04_runic_feature_coverage(self):
        self._verify_sprite_feature("runic_dagger", "Runic Dagger")

    def test_dagger_05_draconic_feature_coverage(self):
        self._verify_sprite_feature("draconic_dagger", "Draconic Dagger")

    # 5 Wand Feature Coverage Tests
    def test_wand_01_apprentice_feature_coverage(self):
        self._verify_sprite_feature("apprentice_wand", "Apprentice Wood Wand")

    def test_wand_02_arcane_feature_coverage(self):
        self._verify_sprite_feature("arcane_wand", "Arcane Wand")

    def test_wand_03_frost_feature_coverage(self):
        self._verify_sprite_feature("frost_wand", "Frost Wand")

    def test_wand_04_runic_feature_coverage(self):
        self._verify_sprite_feature("runic_wand", "Runic Wand")

    def test_wand_05_draconic_feature_coverage(self):
        self._verify_sprite_feature("draconic_wand", "Draconic Wand")


# ==============================================================================
# TIER 2: Boundary & Corner Cases
# ==============================================================================
class TestTier2BoundaryAndCornerCases(unittest.TestCase):
    """
    Tier 2 tests verify edge, boundary, and corner constraints:
    - Pure perimeter border transparency (alpha == 0 along outer edges x in {0, 63}, y in {0, 63})
    - Strict binary alpha channel (alpha in {0, 255}, zero semi-transparent antialiased fringing)
    - Canvas containment & margin clearance (bounding box >= 2 pixels away from canvas edges)
    - Centering along canonical horizontal axis (cx close to 31.5) and vertical axis (cy in [24.0, 40.0])
    - Dark perimeter outline integrity (border pixels bordering transparency are dark)
    """

    def _verify_sprite_boundaries(self, base_name: str, display_name: str):
        path = get_sprite_path(base_name)
        check_or_skip_asset(self, path, display_name)

        with Image.open(path) as img:
            arr = np.array(img)
            alpha_channel = arr[..., 3]

            # 1. Perimeter Edge Transparency
            top_max = int(alpha_channel[0, :].max())
            bot_max = int(alpha_channel[63, :].max())
            left_max = int(alpha_channel[:, 0].max())
            right_max = int(alpha_channel[:, 63].max())

            self.assertEqual(
                top_max, 0,
                f"{display_name} ({base_name}): Top perimeter row (y=0) has non-zero alpha: {top_max}"
            )
            self.assertEqual(
                bot_max, 0,
                f"{display_name} ({base_name}): Bottom perimeter row (y=63) has non-zero alpha: {bot_max}"
            )
            self.assertEqual(
                left_max, 0,
                f"{display_name} ({base_name}): Left perimeter column (x=0) has non-zero alpha: {left_max}"
            )
            self.assertEqual(
                right_max, 0,
                f"{display_name} ({base_name}): Right perimeter column (x=63) has non-zero alpha: {right_max}"
            )

            # 2. Four Corner Pixels
            corners = {
                "top-left (0,0)": int(alpha_channel[0, 0]),
                "top-right (0,63)": int(alpha_channel[0, 63]),
                "bottom-left (63,0)": int(alpha_channel[63, 0]),
                "bottom-right (63,63)": int(alpha_channel[63, 63]),
            }
            for corner_name, val in corners.items():
                self.assertEqual(
                    val, 0,
                    f"{display_name} ({base_name}): Corner pixel {corner_name} has non-zero alpha: {val}"
                )

            # 3. Binary Alpha Values ({0, 255})
            unique_alphas = set(np.unique(alpha_channel))
            self.assertTrue(
                unique_alphas.issubset({0, 255}),
                f"{display_name} ({base_name}): Alpha channel contains fractional/non-binary values: {unique_alphas}"
            )

            # 4. Bounding Box & Centering
            bbox = img.getbbox()
            self.assertIsNotNone(
                bbox,
                f"{display_name} ({base_name}): Bounding box is None (image is completely transparent)"
            )
            min_x, min_y, max_x, max_y = bbox

            # Margin check (at least 2 pixels clear of borders: [2, 2, 62, 62])
            self.assertGreaterEqual(
                min_x, 2,
                f"{display_name} ({base_name}): Left bound ({min_x}) violates 2-pixel margin"
            )
            self.assertGreaterEqual(
                min_y, 2,
                f"{display_name} ({base_name}): Top bound ({min_y}) violates 2-pixel margin"
            )
            self.assertLessEqual(
                max_x, 62,
                f"{display_name} ({base_name}): Right bound ({max_x}) violates 2-pixel margin"
            )
            self.assertLessEqual(
                max_y, 62,
                f"{display_name} ({base_name}): Bottom bound ({max_y}) violates 2-pixel margin"
            )

            # Centering checks
            cx = (min_x + max_x) / 2.0
            cy = (min_y + max_y) / 2.0

            self.assertTrue(
                27.5 <= cx <= 35.5,
                f"{display_name} ({base_name}): Horizontal center cx={cx:.2f} outside acceptable range [27.5, 35.5]"
            )
            self.assertTrue(
                24.0 <= cy <= 40.0,
                f"{display_name} ({base_name}): Vertical center cy={cy:.2f} outside acceptable range [24.0, 40.0]"
            )

            # 5. Dark Outline Integrity on Boundary Pixels
            active_mask = (alpha_channel == 255)
            transp_mask = (alpha_channel == 0)
            padded_transp = np.pad(transp_mask, ((1, 1), (1, 1)), constant_values=True)
            adjacent_to_transp = (
                padded_transp[0:64, 1:65] |
                padded_transp[2:66, 1:65] |
                padded_transp[1:65, 0:64] |
                padded_transp[1:65, 2:66]
            )
            border_pixels_mask = active_mask & adjacent_to_transp
            border_rgb = arr[border_pixels_mask, :3]
            if len(border_rgb) > 0:
                luminances = border_rgb.mean(axis=1)
                # At least 70% of outer border pixels should have dark outline styling (luminance < 75)
                dark_ratio = float(np.mean(luminances < 75))
                self.assertGreaterEqual(
                    dark_ratio, 0.70,
                    f"{display_name} ({base_name}): Dark outline ratio on outer perimeter is only {dark_ratio:.1%}, expected >= 70%"
                )

    # 5 Dagger Boundary Tests
    def test_dagger_01_bronze_boundary_and_corners(self):
        self._verify_sprite_boundaries("bronze_dagger", "Bronze Dagger")

    def test_dagger_02_steel_boundary_and_corners(self):
        self._verify_sprite_boundaries("steel_dagger", "Steel Dagger")

    def test_dagger_03_adamantium_boundary_and_corners(self):
        self._verify_sprite_boundaries("adamantium_dagger", "Adamantium Dagger")

    def test_dagger_04_runic_boundary_and_corners(self):
        self._verify_sprite_boundaries("runic_dagger", "Runic Dagger")

    def test_dagger_05_draconic_boundary_and_corners(self):
        self._verify_sprite_boundaries("draconic_dagger", "Draconic Dagger")

    # 5 Wand Boundary Tests
    def test_wand_01_apprentice_boundary_and_corners(self):
        self._verify_sprite_boundaries("apprentice_wand", "Apprentice Wood Wand")

    def test_wand_02_arcane_boundary_and_corners(self):
        self._verify_sprite_boundaries("arcane_wand", "Arcane Wand")

    def test_wand_03_frost_boundary_and_corners(self):
        self._verify_sprite_boundaries("frost_wand", "Frost Wand")

    def test_wand_04_runic_boundary_and_corners(self):
        self._verify_sprite_boundaries("runic_wand", "Runic Wand")

    def test_wand_05_draconic_boundary_and_corners(self):
        self._verify_sprite_boundaries("draconic_wand", "Draconic Wand")


# ==============================================================================
# TIER 3: Cross-Feature Combinations & Scaling Fidelity
# ==============================================================================
class TestTier3CrossFeatureAndScalingFidelity(unittest.TestCase):
    """
    Tier 3 tests verify preview generation fidelity, multi-resolution consistency,
    and cross-asset distinctness:
    - 256x256 preview existence, exact dimensions, and RGBA format
    - Mathematical 4x nearest-neighbor tensor verification:
      Every 4x4 block in the 256x256 preview must be completely uniform (zero blur/antialiasing)
      and identically equal to the corresponding source 64x64 pixel.
    - Inter-asset visual distinctness (no duplicate sprites across weapons)
    - Adversarial check verifying that bilinear down/upsampling fails this test.
    """

    def _verify_preview_scaling_fidelity(self, base_name: str, display_name: str):
        spr_path = get_sprite_path(base_name)
        prev_path = get_preview_path(base_name)

        check_or_skip_asset(self, spr_path, display_name)
        check_or_skip_asset(self, prev_path, f"{display_name} Preview")

        with Image.open(spr_path) as spr_img, Image.open(prev_path) as prev_img:
            self.assertEqual(
                prev_img.format, "PNG",
                f"{display_name} Preview ({base_name}): Expected format 'PNG', got '{prev_img.format}'"
            )
            self.assertEqual(
                prev_img.size, (256, 256),
                f"{display_name} Preview ({base_name}): Expected size (256, 256), got {prev_img.size}"
            )
            self.assertEqual(
                prev_img.mode, "RGBA",
                f"{display_name} Preview ({base_name}): Expected mode 'RGBA', got '{prev_img.mode}'"
            )

            spr_arr = np.array(spr_img)
            prev_arr = np.array(prev_img)

            # Mathematical 4x Nearest-Neighbor Tensor Verification:
            # Reshape (256, 256, 4) into (64, 4, 64, 4, 4) then swap to (64, 64, 4, 4, 4)
            blocks = prev_arr.reshape(64, 4, 64, 4, 4).swapaxes(1, 2)
            b_min = blocks.min(axis=(2, 3))
            b_max = blocks.max(axis=(2, 3))

            # 1. Zero Internal Variance: Min == Max across all 4x4 blocks
            blocks_uniform = np.array_equal(b_min, b_max)
            self.assertTrue(
                blocks_uniform,
                f"{display_name} Preview ({base_name}): Contains non-uniform 4x4 blocks. "
                "Preview was blurred, antialiased, or filtered instead of pure Nearest-Neighbor."
            )

            # 2. Exact Pixel Match with 64x64 Source
            matches_source = np.array_equal(b_min, spr_arr)
            self.assertTrue(
                matches_source,
                f"{display_name} Preview ({base_name}): Reconstructed blocks do not identically match source sprite pixels."
            )

    # 5 Dagger Preview Scaling Tests
    def test_dagger_01_bronze_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("bronze_dagger", "Bronze Dagger")

    def test_dagger_02_steel_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("steel_dagger", "Steel Dagger")

    def test_dagger_03_adamantium_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("adamantium_dagger", "Adamantium Dagger")

    def test_dagger_04_runic_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("runic_dagger", "Runic Dagger")

    def test_dagger_05_draconic_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("draconic_dagger", "Draconic Dagger")

    # 5 Wand Preview Scaling Tests
    def test_wand_01_apprentice_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("apprentice_wand", "Apprentice Wood Wand")

    def test_wand_02_arcane_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("arcane_wand", "Arcane Wand")

    def test_wand_03_frost_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("frost_wand", "Frost Wand")

    def test_wand_04_runic_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("runic_wand", "Runic Wand")

    def test_wand_05_draconic_preview_scaling_fidelity(self):
        self._verify_preview_scaling_fidelity("draconic_wand", "Draconic Wand")

    # Cross-Feature: Pairwise Distinctness across Daggers
    def test_dagger_inter_asset_visual_distinctness(self):
        arrays = []
        names = []
        for base_name, display_name, _, _ in DAGGER_SPECS:
            path = get_sprite_path(base_name)
            if os.path.isfile(path):
                with Image.open(path) as img:
                    arrays.append(np.array(img))
                    names.append(display_name)

        if len(arrays) < 2:
            self.skipTest("Fewer than 2 dagger assets available for distinctness comparison.")

        # Pairwise equality check
        for i in range(len(arrays)):
            for j in range(i + 1, len(arrays)):
                identical = np.array_equal(arrays[i], arrays[j])
                self.assertFalse(
                    identical,
                    f"Dagger assets '{names[i]}' and '{names[j]}' have identical pixel data."
                )

    # Cross-Feature: Pairwise Distinctness across Wands
    def test_wand_inter_asset_visual_distinctness(self):
        arrays = []
        names = []
        for base_name, display_name, _, _ in WAND_SPECS:
            path = get_sprite_path(base_name)
            if os.path.isfile(path):
                with Image.open(path) as img:
                    arrays.append(np.array(img))
                    names.append(display_name)

        if len(arrays) < 2:
            self.skipTest("Fewer than 2 wand assets available for distinctness comparison.")

        for i in range(len(arrays)):
            for j in range(i + 1, len(arrays)):
                identical = np.array_equal(arrays[i], arrays[j])
                self.assertFalse(
                    identical,
                    f"Wand assets '{names[i]}' and '{names[j]}' have identical pixel data."
                )

    # Adversarial Oracle Sensitivity: Verifies that our tensor test correctly detects blurred scaling
    def test_adversarial_nearest_neighbor_oracle_sensitivity(self):
        # Create a synthetic 64x64 checkerboard image
        synth_img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        pixels = synth_img.load()
        for y in range(16, 48):
            for x in range(16, 48):
                if (x + y) % 2 == 0:
                    pixels[x, y] = (255, 100, 50, 255)
                else:
                    pixels[x, y] = (50, 100, 255, 255)

        # 1. Nearest Neighbor 4x -> must pass
        nn_preview = synth_img.resize((256, 256), Image.Resampling.NEAREST)
        nn_arr = np.array(nn_preview)
        nn_blocks = nn_arr.reshape(64, 4, 64, 4, 4).swapaxes(1, 2)
        self.assertTrue(np.array_equal(nn_blocks.min(axis=(2, 3)), nn_blocks.max(axis=(2, 3))))

        # 2. Bilinear 4x -> must fail block uniformity
        bilinear_preview = synth_img.resize((256, 256), Image.Resampling.BILINEAR)
        bi_arr = np.array(bilinear_preview)
        bi_blocks = bi_arr.reshape(64, 4, 64, 4, 4).swapaxes(1, 2)
        self.assertFalse(
            np.array_equal(bi_blocks.min(axis=(2, 3)), bi_blocks.max(axis=(2, 3))),
            "Oracle failed to detect bilinear filtering blur in preview image."
        )


# ==============================================================================
# TIER 4: Real-World Scenarios
# ==============================================================================
class TestTier4RealWorldScenarios(unittest.TestCase):
    """
    Tier 4 tests exercise realistic end-user and integration workloads:
    - Scenario 1: Game Engine Texture Atlas Packing (assemble 64x64 sprites into a grid atlas)
    - Scenario 2: Equipment Progression & Thematic Hierarchy (validate color grading profiles)
    - Scenario 3: Inventory UI 4x Preview Slot Rendering Simulation (alpha composite without fringe)
    - Scenario 4: Automated CI Quality Gate Script Execution (subprocess verify_assets.py -> exit code 0)
    - Scenario 5: Hitbox Anchor & Vertical Axis Centering (collision box symmetry verification)
    """

    def test_scenario_01_game_engine_texture_atlas_packing(self):
        """
        Simulates importing assets into a 2D RPG game engine by packing all available
        64x64 sprites into a single composite texture atlas (5 columns x 2 rows = 320x128).
        Verifies that no edge pixels bleed into adjacent tile coordinates.
        """
        available = []
        for base_name, display_name, _, _ in ALL_SPECS:
            path = get_sprite_path(base_name)
            if os.path.isfile(path):
                with Image.open(path) as img:
                    available.append((base_name, img.copy()))

        if not available:
            self.skipTest("No weapon assets available for texture atlas packing test.")

        atlas_cols = 5
        atlas_rows = (len(available) + atlas_cols - 1) // atlas_cols
        atlas_w = atlas_cols * 64
        atlas_h = atlas_rows * 64
        atlas = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))

        for idx, (name, sprite) in enumerate(available):
            c = idx % atlas_cols
            r = idx // atlas_cols
            atlas.paste(sprite, (c * 64, r * 64), sprite)

        atlas_arr = np.array(atlas)
        # Check perimeter boundary of each tile slot inside atlas:
        for idx in range(len(available)):
            c = idx % atlas_cols
            r = idx // atlas_cols
            x0, y0 = c * 64, r * 64
            # Perimeter of the tile inside atlas must be alpha == 0
            tile_top = atlas_arr[y0, x0:x0 + 64, 3]
            tile_bot = atlas_arr[y0 + 63, x0:x0 + 64, 3]
            tile_left = atlas_arr[y0:y0 + 64, x0, 3]
            tile_right = atlas_arr[y0:y0 + 64, x0 + 63, 3]

            self.assertEqual(int(tile_top.max()), 0, f"Atlas bleeding on tile {idx} top")
            self.assertEqual(int(tile_bot.max()), 0, f"Atlas bleeding on tile {idx} bottom")
            self.assertEqual(int(tile_left.max()), 0, f"Atlas bleeding on tile {idx} left")
            self.assertEqual(int(tile_right.max()), 0, f"Atlas bleeding on tile {idx} right")

    def test_scenario_02_equipment_progression_thematic_grading(self):
        """
        Validates the thematic color grading of the weapon progression tiers:
        - Bronze: Warm coppery alloy (Red component strictly dominates Blue)
        - Steel: Balanced martial steel (Low chromatic variance across R, G, B channels)
        - Adamantium: Dark indestructible teal (Cyan/Teal saturation with Green and Blue dominance)
        - Runic: Mystic blue rune glow (High Blue intensity >= 180)
        - Draconic: Blazing magma and flame (High Red intensity >= 180 and R > B)
        """
        checked_count = 0
        for base_name, display_name, cat, _ in ALL_SPECS:
            path = get_sprite_path(base_name)
            if not os.path.isfile(path):
                continue

            with Image.open(path) as img:
                arr = np.array(img)
                active = arr[arr[..., 3] == 255, :3]
                if len(active) == 0:
                    continue

                checked_count += 1
                mean_r = float(active[:, 0].mean())
                mean_g = float(active[:, 1].mean())
                mean_b = float(active[:, 2].mean())
                max_r = int(active[:, 0].max())
                max_b = int(active[:, 2].max())

                if "bronze" in base_name:
                    self.assertGreater(
                        mean_r, mean_b + 20,
                        f"{display_name}: Expected warm reddish-brown hue (R > B + 20), got R={mean_r:.1f}, B={mean_b:.1f}"
                    )
                elif "steel" in base_name:
                    diff_rg = abs(mean_r - mean_g)
                    diff_gb = abs(mean_g - mean_b)
                    self.assertLess(
                        diff_rg + diff_gb, 55,
                        f"{display_name}: Expected neutral steel hue (low RGB channel variance), got diff={diff_rg + diff_gb:.1f}"
                    )
                elif "adamantium" in base_name:
                    self.assertGreater(
                        mean_b, mean_r,
                        f"{display_name}: Expected cold teal/cyan dominance (B > R), got B={mean_b:.1f}, R={mean_r:.1f}"
                    )
                elif "runic" in base_name:
                    self.assertGreaterEqual(
                        max_b, 180,
                        f"{display_name}: Expected glowing sapphire/cyan rune highlights (max B >= 180), got {max_b}"
                    )
                elif "draconic" in base_name:
                    self.assertGreaterEqual(
                        max_r, 180,
                        f"{display_name}: Expected blazing flame highlights (max R >= 180), got {max_r}"
                    )

        if checked_count == 0:
            self.skipTest("No weapon sprites available for thematic progression grading test.")

    def test_scenario_03_inventory_preview_composition(self):
        """
        Simulates rendering a 256x256 weapon preview inside an RPG inventory item slot
        over an inventory background texture (dark slate #1B1E2B).
        Verifies that alpha blending leaves background intact where alpha=0, and
        solid weapon colors without halo artifacts where alpha=255.
        """
        tested_any = False
        bg_color = (27, 30, 43, 255)  # #1B1E2B
        for base_name, display_name, _, _ in ALL_SPECS:
            prev_path = get_preview_path(base_name)
            if not os.path.isfile(prev_path):
                continue

            tested_any = True
            with Image.open(prev_path) as prev_img:
                slot_canvas = Image.new("RGBA", (256, 256), bg_color)
                slot_canvas.alpha_composite(prev_img)

                comp_arr = np.array(slot_canvas)
                prev_arr = np.array(prev_img)

                # Outer corners must match slot background exactly
                top_left = tuple(comp_arr[0, 0])
                self.assertEqual(
                    top_left, bg_color,
                    f"{display_name} Preview: Outer corner does not match inventory background after composite: {top_left}"
                )

                # Active pixels must retain their RGB values
                active_mask = (prev_arr[..., 3] == 255)
                active_orig_rgb = prev_arr[active_mask, :3]
                active_comp_rgb = comp_arr[active_mask, :3]
                self.assertTrue(
                    np.array_equal(active_orig_rgb, active_comp_rgb),
                    f"{display_name} Preview: Color distortion occurred during alpha compositing into inventory slot"
                )

        if not tested_any:
            self.skipTest("No preview assets available for inventory slot composition test.")

    def test_scenario_04_ci_verification_script_execution(self):
        """
        Checks automated CI/CD quality gate contract:
        Executes verify_assets.py in a standalone subprocess and verifies:
        - Script terminates with exit code 0
        - Standard output contains success confirmation
        """
        verify_script = os.path.join(WORKSPACE, "verify_assets.py")
        if not os.path.isfile(verify_script):
            msg = "verify_assets.py is not present on disk."
            if STRICT_E2E:
                self.fail(f"[STRICT_E2E] {msg}")
            else:
                self.skipTest(f"{msg} (Worker M3 has not yet created verify_assets.py)")

        # Run verify_assets.py via Python executable
        cmd = [sys.executable, verify_script, "--dir", WORKSPACE]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15)

        self.assertEqual(
            proc.returncode, 0,
            f"verify_assets.py failed with exit code {proc.returncode}.\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
        self.assertIn(
            "PASS", proc.stdout.upper(),
            f"verify_assets.py stdout did not contain expected PASS status: {proc.stdout}"
        )

    def test_scenario_05_sprite_hitbox_anchor_symmetry(self):
        """
        Verifies hitbox and anchor symmetry across all generated weapon sprites:
        In standard 2D RPG physics, symmetric vertical weapons require horizontal
        centering around X=31.5 within +/- 3.5 pixels, allowing standard collision
        box anchoring without gameplay hitbox drift.
        """
        checked_count = 0
        for base_name, display_name, _, _ in ALL_SPECS:
            spr_path = get_sprite_path(base_name)
            if not os.path.isfile(spr_path):
                continue

            with Image.open(spr_path) as img:
                bbox = img.getbbox()
                if bbox is None:
                    continue
                checked_count += 1
                min_x, _, max_x, _ = bbox
                cx = (min_x + max_x) / 2.0
                offset = abs(cx - 31.5)
                self.assertLessEqual(
                    offset, 3.5,
                    f"{display_name} ({base_name}): Horizontal center cx={cx:.1f} deviates by {offset:.1f}px from 31.5, exceeding 3.5px hitbox tolerance."
                )

        if checked_count == 0:
            self.skipTest("No weapon sprites available to check hitbox anchor symmetry.")


# ==============================================================================
# Acceptance Gate Summary Runner
# ==============================================================================
def run_all_tests() -> unittest.TestResult:
    """Convenience runner returning test result summary."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestTier1FeatureCoverage))
    suite.addTests(loader.loadTestsFromTestCase(TestTier2BoundaryAndCornerCases))
    suite.addTests(loader.loadTestsFromTestCase(TestTier3CrossFeatureAndScalingFidelity))
    suite.addTests(loader.loadTestsFromTestCase(TestTier4RealWorldScenarios))
    runner = unittest.TextTestRunner(verbosity=2)
    return runner.run(suite)


if __name__ == "__main__":
    unittest.main()
