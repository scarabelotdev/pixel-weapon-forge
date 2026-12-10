"""
forge_wands.py
Procedural Pixel Art Generator for 5 RPG Wand Sprites (64x64 RGBA)
and corresponding 256x256 Nearest-Neighbor Previews.

Visual & Magical Progression:
1. Apprentice Wood Wand: Carved natural oak with amber/quartz focus tip (#221408 outline)
2. Arcane Wand: Polished ebony wood topped with amethyst orb in gold cradle (#150E1E outline)
3. Frost Wand: Crystalline icy shaft with glowing cyan/frost glacial star tip (#0A1824 outline)
4. Runic Wand: Ancient silver wand wrapped in glowing mystic sapphire runes (#081220 outline)
5. Draconic Wand: Scorched dragon-horn wood with flaming dragon eye core (#140502 outline)

Standards:
- RGBA mode, 64x64 dimensions for sprites, 256x256 for previews
- Exactly centered horizontally along X=31.5 (columns 31 and 32)
- Pure transparent background: all 4 outer borders (x in {0,63}, y in {0,63}) have alpha == 0
- Pure binary alpha ({0, 255})
- Crisp 1-pixel dark selective outline
- Nearest-neighbor 4x scaling for previews without blur
"""

import os
import numpy as np
from PIL import Image

WORKSPACE = os.path.dirname(os.path.abspath(__file__))

# -----------------------------------------------------------------------------
# Color Palettes (RGBA)
# -----------------------------------------------------------------------------

# 1. Apprentice Wood Wand
PAL_APPRENTICE = {
    "outline": (34, 20, 8, 255),          # #221408
    "outline_light": (52, 32, 14, 255),    # subtle sel-out highlight
    "wood_deep": (78, 44, 18, 255),       # #4E2C12
    "wood_core": (124, 74, 34, 255),      # #7C4A22
    "wood_mid": (170, 110, 56, 255),      # #AA6E38
    "wood_high": (206, 150, 90, 255),     # #CE965A
    "wood_apex": (236, 196, 148, 255),    # #ECC494
    "amber_deep": (156, 84, 8, 255),      # #9C5408
    "amber_body": (232, 156, 28, 255),    # #E89C1C
    "amber_light": (254, 216, 98, 255),   # #FED862
    "amber_spark": (255, 246, 200, 255),  # #FFF6C8
    "grip_cord": (94, 54, 24, 255),       # #5E3618
    "grip_shade": (50, 26, 10, 255),      # #321A0A
}

# 2. Arcane Wand
PAL_ARCANE = {
    "outline": (21, 14, 30, 255),          # #150E1E
    "outline_light": (36, 24, 50, 255),    # subtle sel-out highlight
    "ebony_deep": (26, 20, 34, 255),       # #1A1422
    "ebony_core": (48, 38, 60, 255),       # #30263C
    "ebony_rim": (84, 72, 102, 255),       # #544866
    "gold_shadow": (110, 74, 8, 255),      # #6E4A08
    "gold_mid": (198, 148, 24, 255),       # #C69418
    "gold_light": (248, 208, 72, 255),     # #F8D048
    "gold_spark": (255, 245, 170, 255),
    "amethyst_deep": (64, 10, 114, 255),   # #400A72
    "amethyst_body": (132, 28, 196, 255),  # #841CC4
    "amethyst_glow": (186, 72, 240, 255),  # #BA48F0
    "amethyst_high": (228, 158, 255, 255), # #E49EFF
    "amethyst_apex": (248, 230, 255, 255), # #F8E6FF
    "grip_velvet": (34, 22, 44, 255),
}

# 3. Frost Wand
PAL_FROST = {
    "outline": (10, 24, 36, 255),          # #0A1824
    "outline_light": (18, 38, 56, 255),    # subtle sel-out highlight
    "ice_crevasse": (16, 60, 88, 255),     # #103C58
    "ice_core": (36, 110, 152, 255),       # #246E98
    "ice_mid": (76, 178, 220, 255),        # #4CB2DC
    "ice_glow": (134, 222, 250, 255),      # #86DEFA
    "ice_glint": (232, 250, 255, 255),     # #E8FAFF
    "ice_apex": (255, 255, 255, 255),      # #FFFFFF
    "silver_shadow": (96, 124, 148, 255),  # #607C94
    "silver_light": (176, 204, 216, 255),  # #B0CCD8
    "frost_grip": (50, 80, 104, 255),
}

# 4. Runic Wand
PAL_RUNIC = {
    "outline": (8, 18, 32, 255),           # #081220
    "outline_light": (16, 30, 50, 255),    # subtle sel-out highlight
    "silver_shadow": (70, 82, 110, 255),   # #46526E
    "silver_mid": (140, 156, 184, 255),    # #8C9CB8
    "silver_high": (204, 216, 238, 255),   # #CCD8EE
    "silver_apex": (242, 246, 254, 255),   # #F2F6FE
    "rune_glow": (0, 164, 255, 255),       # #00A4FF
    "rune_core": (220, 255, 255, 255),     # #DCFFFF
    "sapphire_deep": (14, 68, 152, 255),   # #0E4498
    "sapphire_body": (34, 146, 228, 255),  # #2292E4
    "sapphire_core": (194, 242, 255, 255), # #C2F2FF
    "astral_halo": (78, 184, 255, 255),    # #4EB8FF
    "grip_navy": (24, 24, 46, 255),        # #18182E
    "grip_stitch": (44, 53, 88, 255),
}

# 5. Draconic Wand
PAL_DRACONIC = {
    "outline": (20, 5, 2, 255),            # #140502
    "outline_light": (36, 10, 5, 255),     # subtle sel-out highlight
    "ash_shadow": (36, 20, 18, 255),       # #241412
    "horn_tone": (72, 38, 32, 255),        # #482620
    "bone_light": (124, 68, 54, 255),      # #7C4436
    "char_high": (176, 104, 84, 255),      # #B06854
    "lava_pulse": (255, 136, 20, 255),     # #FF8814
    "lava_hot": (255, 200, 40, 255),
    "flame_red": (255, 56, 8, 255),        # #FF3808
    "flame_gold": (255, 164, 24, 255),     # #FFA418
    "flame_spark": (255, 220, 50, 255),    # #FFDC32
    "eye_pupil": (16, 4, 0, 255),          # #100400
    "eye_iris": (255, 210, 0, 255),        # #FFD200
    "eye_sclera": (220, 98, 0, 255),       # #DC6200
    "eye_spec": (255, 255, 210, 255),
    "claw_bone": (50, 22, 20, 255),        # #321614
    "brass_rivet": (212, 120, 20, 255),
    "bone_fang": (232, 200, 164, 255),
}

# -----------------------------------------------------------------------------
# Pixel Canvas Helper
# -----------------------------------------------------------------------------

class WandCanvas:
    def __init__(self):
        self.w = 64
        self.h = 64
        self.arr = np.zeros((64, 64, 4), dtype=np.uint8)

    def set(self, x, y, color):
        if 0 <= x < 64 and 0 <= y < 64:
            self.arr[y, x] = color

    def get(self, x, y):
        if 0 <= x < 64 and 0 <= y < 64:
            return tuple(self.arr[y, x])
        return (0, 0, 0, 0)

    def is_set(self, x, y):
        if 0 <= x < 64 and 0 <= y < 64:
            return self.arr[y, x, 3] > 0
        return False

    def fill_span(self, y, x_start, x_end, color):
        for x in range(x_start, x_end + 1):
            self.set(x, y, color)

    def apply_selective_outline(self, dark_outline, light_outline=None):
        """Wraps all boundary pixels (opaque pixels adjacent to transparent ones)
        in a crisp 1-pixel dark selective outline.
        Light outline is applied where the pixel faces top-left (directional lighting).
        """
        if light_outline is None:
            light_outline = dark_outline

        alpha = self.arr[..., 3]
        boundary_pixels = []

        for y in range(64):
            for x in range(64):
                if alpha[y, x] == 255:
                    # Check 4-connectivity for transparency
                    is_edge = False
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = x + dx, y + dy
                        if nx < 0 or nx >= 64 or ny < 0 or ny >= 64 or alpha[ny, nx] == 0:
                            is_edge = True
                            break
                    if is_edge:
                        boundary_pixels.append((x, y))

        for x, y in boundary_pixels:
            # Check orientation to light source (top-left)
            # A boundary pixel faces top-left if its top or left neighbor is transparent
            top_open = (y == 0 or alpha[y - 1, x] == 0)
            left_open = (x == 0 or alpha[y, x - 1] == 0)
            if (top_open or left_open) and not (x > 33 and y > 20):
                self.arr[y, x] = light_outline
            else:
                self.arr[y, x] = dark_outline

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.arr, mode="RGBA")


# -----------------------------------------------------------------------------
# Wand 1: Apprentice Wood Wand
# -----------------------------------------------------------------------------

def forge_apprentice_wand() -> Image.Image:
    cv = WandCanvas()
    p = PAL_APPRENTICE

    # 1. Amber Quartz Crystal Spire (Y: 5..17)
    # Tapered hexagonal crystal spire, fully seated into socket
    tip_spans = {
        5: (31, 32),
        6: (31, 32),
        7: (30, 33),
        8: (29, 34),
        9: (29, 34),
        10: (28, 35),
        11: (28, 35),
        12: (28, 35),
        13: (29, 34),
        14: (29, 34),
        15: (29, 34),
        16: (30, 33),
        17: (30, 33),
    }
    for y, (x0, x1) in tip_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 30:
                cv.set(x, y, p["amber_light"])
            elif x <= 32:
                cv.set(x, y, p["amber_body"])
            else:
                cv.set(x, y, p["amber_deep"])

    # Faceted crystal specular spark
    cv.set(31, 6, p["amber_spark"])
    cv.set(30, 7, p["amber_spark"])
    cv.set(31, 7, p["amber_spark"])
    cv.set(29, 9, p["amber_spark"])
    cv.set(30, 9, p["amber_spark"])
    cv.set(30, 10, p["amber_light"])

    # 2. Carved Oak Prongs & Cradle (Y: 14..23)
    # Left and right wooden claws gripping crystal base
    cv.fill_span(14, 26, 28, p["wood_mid"])
    cv.fill_span(15, 26, 28, p["wood_high"])
    cv.fill_span(16, 26, 29, p["wood_high"])
    cv.fill_span(17, 26, 29, p["wood_high"])

    cv.fill_span(14, 35, 37, p["wood_deep"])
    cv.fill_span(15, 35, 37, p["wood_deep"])
    cv.fill_span(16, 34, 37, p["wood_core"])
    cv.fill_span(17, 34, 37, p["wood_core"])

    # Cradle body cupping the crystal base (Y: 18..23)
    cradle_spans = {
        18: (26, 37),
        19: (26, 37),
        20: (27, 36),
        21: (27, 36),
        22: (28, 35),
        23: (28, 35),
    }
    for y, (x0, x1) in cradle_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 28:
                cv.set(x, y, p["wood_high"])
            elif x <= 31:
                cv.set(x, y, p["wood_mid"])
            elif x <= 34:
                cv.set(x, y, p["wood_core"])
            else:
                cv.set(x, y, p["wood_deep"])

    # Wood carved knurl highlight
    cv.set(27, 18, p["wood_apex"])
    cv.set(28, 19, p["wood_apex"])
    cv.set(27, 20, p["wood_high"])

    # 3. Upper Ferrule / Collar (Y: 24..26)
    for y in range(24, 27):
        cv.fill_span(y, 28, 35, p["wood_core"])
        cv.set(28, y, p["wood_high"])
        cv.set(29, y, p["wood_high"])
        cv.set(34, y, p["wood_deep"])
        cv.set(35, y, p["wood_deep"])
    cv.set(30, 25, p["wood_apex"])

    # 4. Oak Shaft with Carved Spiral Grain (Y: 27..43)
    for y in range(27, 44):
        cv.set(29, y, p["wood_high"])
        cv.set(30, y, p["wood_high"])
        cv.set(31, y, p["wood_mid"])
        cv.set(32, y, p["wood_core"])
        cv.set(33, y, p["wood_deep"])
        cv.set(34, y, p["wood_deep"])

    # Carved diagonal wood grain spirals
    spiral_points = [
        (30, 28), (31, 29), (32, 30), (33, 31),
        (30, 32), (31, 33), (32, 34), (33, 35),
        (30, 36), (31, 37), (32, 38), (33, 39),
        (30, 40), (31, 41), (32, 42), (33, 43),
    ]
    for sx, sy in spiral_points:
        cv.set(sx, sy, p["amber_light"])
        if sx > 29:
            cv.set(sx - 1, sy, p["wood_apex"])

    # 5. Grip Collar & Leather Cord Wrap (Y: 44..52)
    # Flange ring top
    cv.fill_span(44, 28, 35, p["wood_mid"])
    cv.set(28, 44, p["wood_high"])
    cv.set(29, 44, p["wood_high"])
    cv.set(35, 44, p["wood_deep"])

    # Cord-wrapped handle
    for y in range(45, 52):
        cv.set(29, y, p["grip_cord"])
        cv.set(30, y, p["wood_mid"])
        cv.set(31, y, p["grip_cord"])
        cv.set(32, y, p["grip_shade"])
        cv.set(33, y, p["grip_shade"])
        cv.set(34, y, p["wood_deep"])
        if y % 2 == 0:
            cv.set(30, y, p["wood_high"])
            cv.set(31, y, p["amber_light"])
        else:
            cv.set(32, y, p["wood_high"])

    # Flange ring bottom
    cv.fill_span(52, 28, 35, p["wood_mid"])
    cv.set(28, 52, p["wood_high"])
    cv.set(35, 52, p["wood_deep"])

    # 6. Carved Oak Pommel & Amber Bead (Y: 53..58)
    cv.fill_span(53, 29, 34, p["wood_core"])
    cv.fill_span(54, 28, 35, p["wood_mid"])
    cv.fill_span(55, 27, 36, p["wood_mid"])
    cv.fill_span(56, 28, 35, p["wood_core"])
    cv.fill_span(57, 30, 33, p["amber_body"])
    cv.fill_span(58, 31, 32, p["amber_light"])

    # Pommel shading
    cv.set(28, 54, p["wood_high"])
    cv.set(28, 55, p["wood_high"])
    cv.set(29, 55, p["wood_apex"])
    cv.set(35, 55, p["wood_deep"])
    cv.set(36, 55, p["wood_deep"])
    cv.set(31, 57, p["amber_spark"])

    cv.apply_selective_outline(p["outline"], p["outline_light"])
    return cv.to_image()


# -----------------------------------------------------------------------------
# Wand 2: Arcane Wand
# -----------------------------------------------------------------------------

def forge_arcane_wand() -> Image.Image:
    cv = WandCanvas()
    p = PAL_ARCANE

    # 1. Floating Arcane Sparkles at Apex (Y: 5..6)
    cv.set(31, 5, p["amethyst_apex"])
    cv.set(32, 5, p["amethyst_apex"])
    cv.set(30, 6, p["amethyst_high"])
    cv.set(33, 6, p["amethyst_high"])

    # 2. Spherical Glowing Arcane Amethyst Orb (Y: 7..17)
    orb_spans = {
        7: (29, 34),
        8: (28, 35),
        9: (27, 36),
        10: (26, 37),
        11: (26, 37),
        12: (26, 37),
        13: (26, 37),
        14: (27, 36),
        15: (27, 36),
        16: (28, 35),
        17: (29, 34),
    }

    cx_orb, cy_orb = 31.5, 12.0
    for y, (x0, x1) in orb_spans.items():
        for x in range(x0, x1 + 1):
            dist_high = np.hypot(x - 29.5, y - 10.0)
            dist_center = np.hypot(x - cx_orb, y - cy_orb)

            if dist_high < 1.5:
                cv.set(x, y, p["amethyst_apex"])
            elif dist_high < 3.0:
                cv.set(x, y, p["amethyst_high"])
            elif dist_center < 3.5:
                cv.set(x, y, p["amethyst_glow"])
            elif dist_center < 5.0:
                cv.set(x, y, p["amethyst_body"])
            else:
                cv.set(x, y, p["amethyst_deep"])

    # Ambient bounce at lower-right
    cv.set(34, 15, p["amethyst_glow"])
    cv.set(35, 14, p["amethyst_glow"])
    cv.set(34, 16, p["amethyst_body"])

    # 3. Golden Chalice / 3-Prong Cradle (Y: 13..23)
    # Left claw prong
    cv.fill_span(13, 25, 26, p["gold_spark"])
    cv.fill_span(14, 25, 26, p["gold_light"])
    cv.fill_span(15, 25, 27, p["gold_light"])
    cv.fill_span(16, 26, 27, p["gold_mid"])
    cv.fill_span(17, 26, 28, p["gold_mid"])

    # Right claw prong
    cv.fill_span(13, 37, 38, p["gold_mid"])
    cv.fill_span(14, 37, 38, p["gold_shadow"])
    cv.fill_span(15, 36, 38, p["gold_shadow"])
    cv.fill_span(16, 36, 37, p["gold_shadow"])
    cv.fill_span(17, 35, 37, p["gold_shadow"])

    # Gold cup base
    cradle_base_spans = {
        18: (27, 36),
        19: (26, 37),
        20: (26, 37),
        21: (27, 36),
        22: (28, 35),
        23: (28, 35),
    }
    for y, (x0, x1) in cradle_base_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 28:
                cv.set(x, y, p["gold_light"])
            elif x <= 31:
                cv.set(x, y, p["gold_mid"])
            elif x <= 34:
                cv.set(x, y, p["gold_mid"])
            else:
                cv.set(x, y, p["gold_shadow"])

    cv.set(27, 19, p["gold_spark"])
    cv.set(28, 19, p["gold_light"])
    cv.set(27, 20, p["gold_spark"])

    # 4. Upper Gold Ferrule (Y: 24..26)
    for y in range(24, 27):
        cv.fill_span(y, 28, 35, p["gold_mid"])
        cv.set(28, y, p["gold_spark"])
        cv.set(29, y, p["gold_light"])
        cv.set(34, y, p["gold_shadow"])
        cv.set(35, y, p["gold_shadow"])

    # 5. Polished Ebony Shaft with Gold Wire Spiral (Y: 27..43)
    for y in range(27, 44):
        cv.set(29, y, p["ebony_rim"])
        cv.set(30, y, p["ebony_rim"])
        cv.set(31, y, p["ebony_core"])
        cv.set(32, y, p["ebony_core"])
        cv.set(33, y, p["ebony_deep"])
        cv.set(34, y, p["ebony_deep"])

    # Gold spiral wire inlay winding down ebony shaft
    gold_spiral = [
        (30, 28), (31, 29), (32, 30), (33, 31),
        (30, 32), (31, 33), (32, 34), (33, 35),
        (30, 36), (31, 37), (32, 38), (33, 39),
        (30, 40), (31, 41), (32, 42), (33, 43),
    ]
    for gx, gy in gold_spiral:
        cv.set(gx, gy, p["gold_light"])
        if gx == 30:
            cv.set(gx, gy, p["gold_spark"])

    # 6. Velvet Grip with Gold Rings (Y: 44..52)
    cv.fill_span(44, 28, 35, p["gold_mid"])
    cv.set(28, 44, p["gold_spark"])
    cv.set(29, 44, p["gold_light"])
    cv.set(35, 44, p["gold_shadow"])

    for y in range(45, 52):
        cv.set(29, y, p["ebony_rim"])
        cv.set(30, y, p["grip_velvet"])
        cv.set(31, y, p["grip_velvet"])
        cv.set(32, y, p["ebony_deep"])
        cv.set(33, y, p["ebony_deep"])
        cv.set(34, y, p["ebony_deep"])
        if y in (46, 48, 50):
            cv.set(31, y, p["gold_light"])
            cv.set(32, y, p["gold_mid"])

    cv.fill_span(52, 28, 35, p["gold_mid"])
    cv.set(28, 52, p["gold_spark"])
    cv.set(35, 52, p["gold_shadow"])

    # 7. Gold Acorn Finial & Amethyst Teardrop (Y: 53..58)
    cv.fill_span(53, 29, 34, p["gold_mid"])
    cv.fill_span(54, 28, 35, p["gold_mid"])
    cv.fill_span(55, 27, 36, p["gold_mid"])
    cv.set(28, 54, p["gold_spark"])
    cv.set(28, 55, p["gold_spark"])
    cv.set(35, 55, p["gold_shadow"])
    cv.set(36, 55, p["gold_shadow"])

    cv.fill_span(56, 29, 34, p["amethyst_body"])
    cv.fill_span(57, 30, 33, p["amethyst_glow"])
    cv.fill_span(58, 31, 32, p["amethyst_apex"])
    cv.set(30, 56, p["amethyst_high"])

    cv.apply_selective_outline(p["outline"], p["outline_light"])
    return cv.to_image()


# -----------------------------------------------------------------------------
# Wand 3: Frost Wand
# -----------------------------------------------------------------------------

def forge_frost_wand() -> Image.Image:
    cv = WandCanvas()
    p = PAL_FROST

    # 1. Intricate Glacial Snowflake / Star Spire Head (Y: 5..23)
    # Vertical spire needle at top
    cv.fill_span(5, 31, 32, p["ice_apex"])
    cv.fill_span(6, 31, 32, p["ice_apex"])
    cv.fill_span(7, 30, 33, p["ice_glint"])

    # Upper diagonal crystal prongs (Y: 8..11)
    cv.fill_span(8, 30, 33, p["ice_glint"])
    cv.set(28, 8, p["ice_apex"])
    cv.set(35, 8, p["ice_mid"])

    cv.fill_span(9, 28, 35, p["ice_glow"])
    cv.set(27, 9, p["ice_apex"])
    cv.set(36, 9, p["ice_core"])

    cv.fill_span(10, 27, 36, p["ice_glow"])
    cv.set(26, 10, p["ice_glint"])
    cv.set(37, 10, p["ice_core"])

    cv.fill_span(11, 28, 35, p["ice_mid"])

    # Lateral snowflake crystal arms extending horizontally at Y: 13..15
    # Left tip at (23..24, 14), right tip at (39..40, 14) -> Width 18!
    cv.fill_span(12, 26, 37, p["ice_glow"])
    cv.fill_span(13, 24, 39, p["ice_glint"])
    cv.fill_span(14, 23, 40, p["ice_apex"])
    cv.fill_span(15, 24, 39, p["ice_glint"])
    cv.fill_span(16, 26, 37, p["ice_glow"])

    # Lower crystal prongs (Y: 17..21)
    cv.fill_span(17, 28, 35, p["ice_mid"])
    cv.set(26, 18, p["ice_glint"])
    cv.fill_span(18, 27, 36, p["ice_core"])
    cv.set(37, 18, p["ice_crevasse"])

    cv.fill_span(19, 27, 36, p["ice_core"])
    cv.fill_span(20, 28, 35, p["ice_crevasse"])
    cv.fill_span(21, 28, 35, p["ice_crevasse"])
    cv.fill_span(22, 29, 34, p["ice_crevasse"])
    cv.fill_span(23, 29, 34, p["ice_crevasse"])

    # Crystalline facet shading
    for y in range(8, 24):
        for x in range(23, 41):
            if cv.is_set(x, y):
                if x <= 27:
                    cv.set(x, y, p["ice_glint"] if y <= 14 else p["ice_glow"])
                elif x <= 30:
                    cv.set(x, y, p["ice_glow"] if y <= 16 else p["ice_mid"])
                elif x <= 33:
                    cv.set(x, y, p["ice_mid"] if y <= 15 else p["ice_core"])
                elif x <= 36:
                    cv.set(x, y, p["ice_core"] if y <= 15 else p["ice_crevasse"])
                else:
                    cv.set(x, y, p["ice_crevasse"])

    # Brilliant cryo snowflake core facets
    cv.set(31, 5, p["ice_apex"])
    cv.set(32, 5, p["ice_apex"])
    cv.set(31, 7, p["ice_apex"])
    cv.set(28, 8, p["ice_apex"])
    cv.set(27, 9, p["ice_apex"])
    cv.set(24, 13, p["ice_apex"])
    cv.set(23, 14, p["ice_apex"])
    cv.set(24, 14, p["ice_glint"])
    cv.set(31, 13, p["ice_apex"])
    cv.set(32, 13, p["ice_glint"])
    cv.set(31, 14, p["ice_apex"])
    cv.set(32, 14, p["ice_glint"])
    cv.set(40, 14, p["ice_crevasse"])

    # 2. Frosted Silver Collar (Y: 24..26)
    for y in range(24, 27):
        cv.fill_span(y, 28, 35, p["silver_light"])
        cv.set(28, y, p["ice_apex"])
        cv.set(29, y, p["silver_light"])
        cv.set(34, y, p["silver_shadow"])
        cv.set(35, y, p["silver_shadow"])

    # 3. Crystalline Ice Shaft with Cyan Fissures (Y: 27..43)
    for y in range(27, 44):
        cv.set(29, y, p["ice_glint"])
        cv.set(30, y, p["ice_glow"])
        cv.set(31, y, p["ice_mid"])
        cv.set(32, y, p["ice_core"])
        cv.set(33, y, p["ice_crevasse"])
        cv.set(34, y, p["ice_crevasse"])

    # Cyan crystalline fissures running down the shaft
    fissures = [
        (30, 28), (31, 29), (31, 30), (32, 31),
        (30, 33), (31, 34), (32, 35), (33, 36),
        (30, 38), (31, 39), (32, 40),
    ]
    for fx, fy in fissures:
        cv.set(fx, fy, p["ice_apex"])

    # 4. Frosted Silver Grip (Y: 44..52)
    cv.fill_span(44, 28, 35, p["silver_light"])
    cv.set(28, 44, p["ice_apex"])
    cv.set(35, 44, p["silver_shadow"])

    for y in range(45, 52):
        cv.set(29, y, p["silver_light"])
        cv.set(30, y, p["frost_grip"])
        cv.set(31, y, p["frost_grip"])
        cv.set(32, y, p["silver_shadow"])
        cv.set(33, y, p["silver_shadow"])
        cv.set(34, y, p["silver_shadow"])
        if y % 2 == 0:
            cv.set(31, y, p["silver_light"])
            cv.set(32, y, p["silver_light"])

    cv.fill_span(52, 28, 35, p["silver_light"])
    cv.set(28, 52, p["ice_apex"])
    cv.set(35, 52, p["silver_shadow"])

    # 5. Faceted Glacial Ice Shard Finial (Y: 53..58)
    cv.fill_span(53, 28, 35, p["silver_shadow"])
    cv.fill_span(54, 28, 35, p["ice_mid"])
    cv.fill_span(55, 29, 34, p["ice_glow"])
    cv.fill_span(56, 30, 33, p["ice_glint"])
    cv.fill_span(57, 31, 32, p["ice_apex"])
    cv.fill_span(58, 31, 32, p["ice_apex"])

    cv.set(29, 55, p["ice_apex"])
    cv.set(30, 56, p["ice_apex"])
    cv.set(34, 55, p["ice_crevasse"])

    cv.apply_selective_outline(p["outline"], p["outline_light"])
    return cv.to_image()


# -----------------------------------------------------------------------------
# Wand 4: Runic Wand
# -----------------------------------------------------------------------------

def forge_runic_wand() -> Image.Image:
    cv = WandCanvas()
    p = PAL_RUNIC

    # 1. Ancient Silver Winged Crescent Crest Framing Mystic Sapphire (Y: 5..23)
    # Top arch of the crescent ring
    cv.fill_span(5, 29, 34, p["silver_high"])
    cv.fill_span(6, 28, 35, p["silver_mid"])
    cv.fill_span(7, 27, 36, p["silver_mid"])

    # Flared silver wings / arches (Y: 8..23)
    wing_spans = {
        8: (26, 37),
        9: (25, 38),
        10: (24, 39),
        11: (24, 39),
        12: (23, 40), # Maximum span (width 18)
        13: (23, 40),
        14: (24, 39),
        15: (24, 39),
        16: (25, 38),
        17: (25, 38),
        18: (26, 37),
        19: (27, 36),
        20: (27, 36),
        21: (28, 35),
        22: (28, 35),
        23: (28, 35),
    }
    for y, (x0, x1) in wing_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 27:
                cv.set(x, y, p["silver_high"])
            elif x <= 31:
                cv.set(x, y, p["silver_mid"])
            elif x <= 35:
                cv.set(x, y, p["silver_mid"])
            else:
                cv.set(x, y, p["silver_shadow"])

    # Sculpted filigree indentations below the gem (Y: 18..21)
    # Tapering the silver arms to form an open crescent chalice
    for y in range(18, 22):
        cv.set(30, y, p["silver_high"])
        cv.set(31, y, p["silver_mid"])
        cv.set(32, y, p["silver_shadow"])
        cv.set(33, y, p["silver_shadow"])

    # Central Mystic Sapphire Gem (Y: 9..16, X: 28..35)
    sapphire_spans = {
        9: (30, 33),
        10: (29, 34),
        11: (28, 35),
        12: (28, 35),
        13: (28, 35),
        14: (28, 35),
        15: (29, 34),
        16: (30, 33),
    }
    for y, (x0, x1) in sapphire_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 30:
                cv.set(x, y, p["sapphire_core"])
            elif x <= 32:
                cv.set(x, y, p["sapphire_body"])
            else:
                cv.set(x, y, p["sapphire_deep"])

    # Astral halo channels between gem and silver wings
    for y in range(10, 16):
        cv.set(27, y, p["astral_halo"])
        cv.set(36, y, p["astral_halo"])

    # Specular gem highlights
    cv.set(29, 10, p["silver_apex"])
    cv.set(30, 10, p["silver_apex"])
    cv.set(29, 11, p["silver_apex"])
    cv.set(30, 11, p["sapphire_core"])
    cv.set(31, 12, p["sapphire_core"])

    # Silver filigree accents
    cv.set(24, 11, p["silver_apex"])
    cv.set(23, 12, p["silver_apex"])
    cv.set(23, 13, p["silver_high"])
    cv.set(40, 12, p["silver_shadow"])
    cv.set(40, 13, p["silver_shadow"])

    # 2. Silver Banded Ferrule (Y: 24..26)
    for y in range(24, 27):
        cv.fill_span(y, 28, 35, p["silver_mid"])
        cv.set(28, y, p["silver_apex"])
        cv.set(29, y, p["silver_high"])
        cv.set(34, y, p["silver_shadow"])
        cv.set(35, y, p["silver_shadow"])
    cv.set(31, 25, p["rune_core"])
    cv.set(32, 25, p["rune_core"])

    # 3. Ancient Silver Shaft with Glowing Mystic Sapphire Runes (Y: 27..43)
    for y in range(27, 44):
        cv.set(29, y, p["silver_high"])
        cv.set(30, y, p["silver_high"])
        cv.set(31, y, p["silver_mid"])
        cv.set(32, y, p["silver_mid"])
        cv.set(33, y, p["silver_shadow"])
        cv.set(34, y, p["silver_shadow"])

    # Inscribed ancient runes down the shaft
    runes = [
        # Rune 1 (Y: 28..30)
        (31, 28), (32, 28), (31, 29), (32, 30),
        # Rune 2 (Y: 32..35)
        (32, 32), (31, 33), (32, 33), (31, 34), (32, 35),
        # Rune 3 (Y: 37..39)
        (31, 37), (32, 37), (32, 38), (31, 39),
        # Rune 4 (Y: 41..42)
        (31, 41), (32, 42),
    ]
    for rx, ry in runes:
        cv.set(rx, ry, p["rune_core"])
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = rx + dx, ry + dy
            if (nx, ny) not in runes and cv.is_set(nx, ny):
                if nx in (30, 33):
                    cv.set(nx, ny, p["rune_glow"])

    # 4. Mystic Navy Grip (Y: 44..52)
    cv.fill_span(44, 28, 35, p["silver_mid"])
    cv.set(28, 44, p["silver_apex"])
    cv.set(35, 44, p["silver_shadow"])

    for y in range(45, 52):
        cv.set(29, y, p["silver_high"])
        cv.set(30, y, p["grip_navy"])
        cv.set(31, y, p["grip_navy"])
        cv.set(32, y, p["grip_stitch"])
        cv.set(33, y, p["grip_stitch"])
        cv.set(34, y, p["silver_shadow"])
        if y in (46, 48, 50):
            cv.set(31, y, p["silver_apex"])
            cv.set(32, y, p["silver_high"])

    cv.fill_span(52, 28, 35, p["silver_mid"])
    cv.set(28, 52, p["silver_apex"])
    cv.set(35, 52, p["silver_shadow"])

    # 5. Silver Runic Spherical Pommel & Sapphire Core (Y: 53..58)
    cv.fill_span(53, 29, 34, p["silver_mid"])
    cv.fill_span(54, 28, 35, p["silver_high"])
    cv.fill_span(55, 27, 36, p["silver_high"])
    cv.fill_span(56, 27, 36, p["silver_mid"])
    cv.fill_span(57, 28, 35, p["silver_mid"])
    cv.fill_span(58, 30, 33, p["silver_shadow"])

    # Pommel sapphire core
    cv.set(31, 55, p["sapphire_core"])
    cv.set(32, 55, p["sapphire_body"])
    cv.set(31, 56, p["sapphire_core"])
    cv.set(32, 56, p["sapphire_body"])

    cv.set(28, 54, p["silver_apex"])
    cv.set(27, 55, p["silver_apex"])
    cv.set(36, 55, p["silver_shadow"])
    cv.set(36, 56, p["silver_shadow"])

    cv.apply_selective_outline(p["outline"], p["outline_light"])
    return cv.to_image()


# -----------------------------------------------------------------------------
# Wand 5: Draconic Wand
# -----------------------------------------------------------------------------

def forge_draconic_wand() -> Image.Image:
    cv = WandCanvas()
    p = PAL_DRACONIC

    # 1. Flickering Corona Flames at Crown (Y: 5..9)
    # Multiple licking tongues of flame above the dragon eye
    # Center flame tip
    cv.set(31, 5, p["flame_spark"])
    cv.set(32, 5, p["flame_spark"])

    # Left & right licking flame tongues
    cv.fill_span(6, 30, 33, p["flame_gold"])
    cv.set(31, 6, p["flame_spark"])

    cv.fill_span(7, 29, 34, p["flame_red"])
    cv.set(29, 7, p["flame_gold"])
    cv.set(30, 7, p["flame_spark"])
    cv.set(31, 7, p["flame_spark"])
    cv.set(32, 7, p["flame_gold"])

    cv.fill_span(8, 28, 35, p["flame_red"])
    cv.set(28, 8, p["flame_gold"])
    cv.set(29, 8, p["flame_spark"])
    cv.set(30, 8, p["flame_spark"])
    cv.set(32, 8, p["flame_gold"])

    cv.fill_span(9, 27, 36, p["flame_red"])
    cv.set(28, 9, p["flame_gold"])
    cv.set(29, 9, p["flame_spark"])
    cv.set(34, 9, p["flame_gold"])

    # 2. Skeletal Dragon Bone Claw Brazier & Flaming Dragon Eye (Y: 10..23)
    # Sharp curving bone talons gripping the eye
    claw_spans = {
        10: (25, 38),
        11: (24, 39),
        12: (23, 40), # Widest talon reach (width 18)
        13: (23, 40),
        14: (24, 39),
        15: (24, 39),
        16: (25, 38),
        17: (26, 37),
        18: (26, 37),
    }
    for y, (x0, x1) in claw_spans.items():
        # Outer bone claw highlights and shadows
        cv.fill_span(y, x0, x0 + 1, p["char_high"] if x0 <= 24 else p["bone_light"])
        cv.fill_span(y, x1 - 1, x1, p["ash_shadow"])

    # Inward-curving talon points clutching the eye
    cv.set(26, 12, p["char_high"])
    cv.set(26, 13, p["bone_light"])
    cv.set(37, 12, p["horn_tone"])
    cv.set(37, 13, p["ash_shadow"])

    # Brazier socket base (Y: 19..23)
    socket_spans = {
        19: (26, 37),
        20: (26, 37),
        21: (27, 36),
        22: (28, 35),
        23: (28, 35),
    }
    for y, (x0, x1) in socket_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 28:
                cv.set(x, y, p["char_high"])
            elif x <= 31:
                cv.set(x, y, p["bone_light"])
            elif x <= 34:
                cv.set(x, y, p["horn_tone"])
            else:
                cv.set(x, y, p["ash_shadow"])

    # Brass rivets on socket
    cv.set(28, 20, p["brass_rivet"])
    cv.set(35, 20, p["brass_rivet"])
    cv.set(29, 22, p["brass_rivet"])
    cv.set(34, 22, p["brass_rivet"])

    # Flaming Dragon Eye (X: 27..36, Y: 10..18)
    eye_spans = {
        10: (28, 35),
        11: (27, 36),
        12: (26, 37),
        13: (26, 37),
        14: (26, 37),
        15: (26, 37),
        16: (27, 36),
        17: (27, 36),
        18: (28, 35),
    }
    for y, (x0, x1) in eye_spans.items():
        for x in range(x0, x1 + 1):
            dist_x = abs(x - 31.5)
            if dist_x < 1.0:
                # Vertical slit pupil
                cv.set(x, y, p["eye_pupil"])
            elif dist_x < 2.5:
                # Glowing amber-yellow iris
                cv.set(x, y, p["eye_iris"])
            elif dist_x < 4.0:
                # Fiery orange sclera
                cv.set(x, y, p["eye_sclera"])
            else:
                # Deep volcanic red rim
                cv.set(x, y, p["flame_red"])

    # Pupil ends
    cv.set(31, 10, p["eye_sclera"])
    cv.set(32, 10, p["eye_sclera"])
    cv.set(31, 18, p["eye_sclera"])
    cv.set(32, 18, p["eye_sclera"])

    # Specular glint on eye
    cv.set(29, 12, p["eye_spec"])
    cv.set(29, 13, p["eye_iris"])

    # 3. Upper Brass Ferrule (Y: 24..26)
    for y in range(24, 27):
        cv.fill_span(y, 28, 35, p["brass_rivet"])
        cv.set(28, y, p["lava_hot"])
        cv.set(29, y, p["brass_rivet"])
        cv.set(34, y, p["ash_shadow"])
        cv.set(35, y, p["ash_shadow"])

    # 4. Scorched Dragon-Horn Shaft with Snaking Molten Lava Vein (Y: 27..43)
    for y in range(27, 44):
        cv.set(29, y, p["char_high"])
        cv.set(30, y, p["bone_light"])
        cv.set(31, y, p["horn_tone"])
        cv.set(32, y, p["horn_tone"])
        cv.set(33, y, p["ash_shadow"])
        cv.set(34, y, p["ash_shadow"])

    # Molten lava vein snaking down the shaft fuller
    for y in range(27, 44):
        if y % 2 == 0:
            cv.set(31, y, p["lava_hot"])
            cv.set(32, y, p["ash_shadow"])
        else:
            cv.set(31, y, p["horn_tone"])
            cv.set(32, y, p["lava_pulse"])

    # 5. Scaled Dragon Bone Grip (Y: 44..52)
    cv.fill_span(44, 28, 35, p["brass_rivet"])
    cv.set(28, 44, p["lava_hot"])
    cv.set(35, 44, p["ash_shadow"])

    for y in range(45, 52):
        cv.set(29, y, p["char_high"])
        cv.set(30, y, p["bone_light"])
        cv.set(31, y, p["horn_tone"])
        cv.set(32, y, p["horn_tone"])
        cv.set(33, y, p["ash_shadow"])
        cv.set(34, y, p["ash_shadow"])
        if y % 2 == 0:
            cv.set(30, y, p["char_high"])
            cv.set(31, y, p["brass_rivet"])

    cv.fill_span(52, 28, 35, p["brass_rivet"])
    cv.set(28, 52, p["lava_hot"])
    cv.set(35, 52, p["ash_shadow"])

    # 6. Dragon Fang Pommel (Y: 53..58)
    cv.fill_span(53, 29, 34, p["brass_rivet"])
    cv.fill_span(54, 28, 35, p["horn_tone"])
    cv.fill_span(55, 28, 35, p["bone_light"])
    cv.fill_span(56, 29, 34, p["bone_fang"])
    cv.fill_span(57, 30, 33, p["bone_fang"])
    cv.fill_span(58, 31, 32, p["bone_fang"])

    cv.set(28, 54, p["char_high"])
    cv.set(28, 55, p["char_high"])
    cv.set(29, 56, p["char_high"])
    cv.set(35, 55, p["ash_shadow"])
    cv.set(34, 56, p["ash_shadow"])

    cv.apply_selective_outline(p["outline"], p["outline_light"])
    return cv.to_image()


# -----------------------------------------------------------------------------
# Main Generation Execution & Preview Scaling
# -----------------------------------------------------------------------------

WAND_SPECS = [
    ("apprentice_wand_64x64.png", "apprentice_wand_64x64_preview_256.png", forge_apprentice_wand, "Apprentice Wood Wand"),
    ("arcane_wand_64x64.png", "arcane_wand_64x64_preview_256.png", forge_arcane_wand, "Arcane Wand"),
    ("frost_wand_64x64.png", "frost_wand_64x64_preview_256.png", forge_frost_wand, "Frost Wand"),
    ("runic_wand_64x64.png", "runic_wand_64x64_preview_256.png", forge_runic_wand, "Runic Wand"),
    ("draconic_wand_64x64.png", "draconic_wand_64x64_preview_256.png", forge_draconic_wand, "Draconic Wand"),
]

def main():
    print("=" * 72)
    print("FORGING 5 RPG WAND SPRITES & 256x256 PREVIEWS")
    print("=" * 72)

    for spr_name, prev_name, forge_fn, title in WAND_SPECS:
        spr_path = os.path.join(WORKSPACE, spr_name)
        prev_path = os.path.join(WORKSPACE, prev_name)

        # 1. Generate 64x64 Sprite
        img_64 = forge_fn()
        img_64.save(spr_path, format="PNG")

        # 2. Generate 256x256 Preview via Nearest Neighbor
        img_256 = img_64.resize((256, 256), Image.Resampling.NEAREST)
        img_256.save(prev_path, format="PNG")

        # 3. Verification Metrics
        arr = np.array(img_64)
        alpha = arr[..., 3]
        active = int(np.count_nonzero(alpha == 255))
        bbox = img_64.getbbox()
        cx = (bbox[0] + bbox[2]) / 2.0 if bbox else 0.0
        cy = (bbox[1] + bbox[3]) / 2.0 if bbox else 0.0

        print(f"[{title}]")
        print(f"  Sprite:  {spr_name} (64x64 RGBA)")
        print(f"  Preview: {prev_name} (256x256 RGBA, 4x Nearest-Neighbor)")
        print(f"  BBox:    {bbox} | Center: ({cx:.1f}, {cy:.1f}) | Pixels: {active}")

    print("=" * 72)
    print("ALL 5 WANDS AND PREVIEWS GENERATED SUCCESSFULLY!")
    print("=" * 72)

if __name__ == "__main__":
    main()
