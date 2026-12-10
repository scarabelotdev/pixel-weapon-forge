"""
================================================================================
RPG Weapons Pixel Art: Procedural Dagger Forge (forge_daggers.py)
================================================================================
Generates 5 functional 64x64 pixel art RPG daggers and 256x256 nearest-neighbor
previews matching the 16-bit RPG aesthetic of existing sword assets:
1. Bronze Dagger: Reddish-brown ancient copper alloy, leaf-shaped blade,
   simple stitched leather wrap, sculpted bronze ring pommel.
2. Steel Dagger: Polished silver-gray double-edged stiletto blade, balanced
   crossguard with ball terminals, cord wrap grip, faceted diamond pommel.
3. Adamantium Dagger: Dark indestructible cyan/teal alloy, sleek neon edge
   highlights, swept-wing crossguard, obsidian grip, razor shard pommel.
4. Runic Dagger: Enchanted mythril silver blade engraved with glowing sapphire
   mystic runes, radiant hilt sapphire star gem, mystic indigo grip wrap.
5. Draconic Dagger: Scorched volcanic obsidian blade with jagged serrated edge,
   blazing flame highlights, central pulsating molten core vein, dragon bone
   guard with vertical slit glowing dragon eye, curved dragon fang pommel.

Interface Standards:
- Dimensions: Strictly 64x64 pixels (RGBA).
- Previews: Strictly 256x256 pixels (RGBA) via Image.Resampling.NEAREST (4x NN).
- Centering: Horizontally centered along X=31.5 (PIL bbox center X=31.5, Y=32.0).
- Pure Background Transparency: Outer perimeter (X in {0, 63}, Y in {0, 63}) alpha=0.
- Strict Binary Alpha: Alpha channel strictly in {0, 255} with zero fuzzy fringing.
- 1-Pixel Selective Outline: Continuous 1px perimeter tinted to material shadow.
================================================================================
"""

import os
import sys
from PIL import Image


def create_canvas() -> Image.Image:
    """Creates an empty 64x64 RGBA canvas with pure transparent background."""
    return Image.new("RGBA", (64, 64), (0, 0, 0, 0))


def apply_selective_outline(img: Image.Image, outline_color: tuple) -> Image.Image:
    """
    Enforces a strict 1-pixel dark selective outline on all exterior boundary pixels.
    Any non-transparent pixel with a 4-connected transparent neighbor is set to outline_color.
    """
    w, h = img.size
    pix = img.load()
    boundary_pixels = []

    for y in range(h):
        for x in range(w):
            if pix[x, y][3] > 0:
                is_boundary = False
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = x + dx, y + dy
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or pix[nx, ny][3] == 0:
                        is_boundary = True
                        break
                if is_boundary:
                    boundary_pixels.append((x, y))

    for x, y in boundary_pixels:
        pix[x, y] = outline_color

    return img


def save_sprite_and_preview(img: Image.Image, base_name: str, output_dir: str):
    """
    Saves the 64x64 sprite and generates a 4x nearest-neighbor 256x256 preview image.
    """
    sprite_path = os.path.join(output_dir, f"{base_name}_64x64.png")
    preview_path = os.path.join(output_dir, f"{base_name}_64x64_preview_256.png")

    img.save(sprite_path, "PNG")
    preview = img.resize((256, 256), Image.Resampling.NEAREST)
    preview.save(preview_path, "PNG")

    bbox = img.getbbox()
    cx = (bbox[0] + bbox[2]) / 2.0 if bbox else 0
    cy = (bbox[1] + bbox[3]) / 2.0 if bbox else 0
    print(f"[{base_name}] Saved sprite: {sprite_path} (bbox={bbox}, Center=({cx}, {cy}))")
    print(f"[{base_name}] Saved preview: {preview_path}")


# ==============================================================================
# 1. BRONZE DAGGER
# ==============================================================================
def forge_bronze_dagger(output_dir: str = None) -> Image.Image:
    """
    Procedurally renders the Bronze Dagger:
    - Reddish-brown ancient copper alloy
    - Leaf-shaped swelling blade
    - Simple stitched leather wrap grip
    - Sculpted bronze ring pommel
    - Selective outline: #261016 -> RGBA(38, 16, 22, 255)
    """
    img = create_canvas()
    pix = img.load()

    # Palette
    OUTLINE = (38, 16, 22, 255)        # #261016 (Tinted outline)
    DEEP_SHADOW = (92, 37, 24, 255)    # #5C2518
    CORE_SHADOW = (142, 64, 36, 255)   # #8E4024
    MIDTONE = (200, 102, 56, 255)      # #C86638
    HIGHLIGHT = (235, 150, 108, 255)   # #EB966C
    SPECULAR = (248, 206, 184, 255)    # #F8CEB8

    GUARD_MAIN = (168, 85, 44, 255)    # #A8552C
    GUARD_SHADOW = (110, 51, 22, 255)  # #6E3316
    GUARD_LIGHT = (220, 128, 76, 255)

    GRIP_DARK = (50, 20, 4, 255)       # #321404
    GRIP_LIGHT = (80, 34, 8, 255)      # #502208
    GRIP_STITCH = (130, 68, 28, 255)

    POMMEL_LIGHT = (200, 102, 56, 255) # #C86638
    POMMEL_SPEC = (235, 150, 108, 255) # #EB966C
    POMMEL_SHADOW = (110, 51, 22, 255) # #6E3316
    POMMEL_CORE = (70, 30, 14, 255)

    # 1. BLADE - Leaf-shaped swelling blade (y: 8..34)
    # y=8: Tip point
    pix[31, 8] = OUTLINE

    # y=9..10: Tip taper (width 3: 30..32)
    for y in [9, 10]:
        pix[30, y] = OUTLINE
        pix[31, y] = SPECULAR if y == 9 else HIGHLIGHT
        pix[32, y] = OUTLINE

    # y=11..12: Upper blade (width 5: 29..33)
    for y in [11, 12]:
        pix[29, y] = OUTLINE
        pix[30, y] = SPECULAR
        pix[31, y] = MIDTONE
        pix[32, y] = CORE_SHADOW
        pix[33, y] = OUTLINE

    # y=13..15: Narrow upper body (width 7: 28..34)
    for y in range(13, 16):
        pix[28, y] = OUTLINE
        pix[29, y] = SPECULAR if y == 13 else HIGHLIGHT
        pix[30, y] = MIDTONE
        pix[31, y] = CORE_SHADOW
        pix[32, y] = CORE_SHADOW
        pix[33, y] = DEEP_SHADOW
        pix[34, y] = OUTLINE

    # y=16..24: Leaf swell (width 9: 27..35)
    for y in range(16, 25):
        pix[27, y] = OUTLINE
        pix[28, y] = SPECULAR if (y in (18, 19, 20)) else HIGHLIGHT
        pix[29, y] = HIGHLIGHT
        pix[30, y] = MIDTONE
        pix[31, y] = CORE_SHADOW  # Central ridge spine
        pix[32, y] = CORE_SHADOW
        pix[33, y] = DEEP_SHADOW
        pix[34, y] = DEEP_SHADOW
        pix[35, y] = OUTLINE

    # y=25..29: Waist taper (width 7: 28..34)
    for y in range(25, 30):
        pix[28, y] = OUTLINE
        pix[29, y] = HIGHLIGHT
        pix[30, y] = MIDTONE
        pix[31, y] = CORE_SHADOW
        pix[32, y] = CORE_SHADOW
        pix[33, y] = DEEP_SHADOW
        pix[34, y] = OUTLINE

    # y=30..34: Ricasso flare (width 9: 27..35)
    for y in range(30, 35):
        pix[27, y] = OUTLINE
        pix[28, y] = HIGHLIGHT
        pix[29, y] = MIDTONE
        pix[30, y] = MIDTONE
        pix[31, y] = CORE_SHADOW
        pix[32, y] = CORE_SHADOW
        pix[33, y] = DEEP_SHADOW
        pix[34, y] = DEEP_SHADOW
        pix[35, y] = OUTLINE

    # 2. CROSSGUARD - Curved cast bronze quillons (y: 35..38, width 15: 24..38)
    for x in range(26, 37):
        if x in (26, 36):
            pix[x, 35] = OUTLINE
        elif x in (27, 28):
            pix[x, 35] = GUARD_LIGHT
        elif x in (29, 30, 31, 32):
            pix[x, 35] = GUARD_MAIN
        else:
            pix[x, 35] = GUARD_SHADOW

    for x in range(24, 39):
        if x in (24, 38):
            pix[x, 36] = OUTLINE
        elif x in (25, 26, 27):
            pix[x, 36] = GUARD_LIGHT
        elif x in (28, 29, 30, 31, 32):
            pix[x, 36] = GUARD_MAIN
        else:
            pix[x, 36] = GUARD_SHADOW

    for x in range(24, 39):
        if x in (24, 38):
            pix[x, 37] = OUTLINE
        elif x in (25, 26, 27, 28):
            pix[x, 37] = GUARD_MAIN
        else:
            pix[x, 37] = GUARD_SHADOW

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 38] = OUTLINE
        elif x < 31:
            pix[x, 38] = GUARD_MAIN
        else:
            pix[x, 38] = GUARD_SHADOW

    # 3. GRIP - Stitched leather wrap (y: 39..49, width 5: 29..33)
    for y in range(39, 50):
        pix[29, y] = OUTLINE
        stitch_row = (y - 39) % 3
        if stitch_row == 0:
            pix[30, y] = GRIP_LIGHT
            pix[31, y] = GRIP_STITCH
            pix[32, y] = GRIP_DARK
        elif stitch_row == 1:
            pix[30, y] = GRIP_STITCH
            pix[31, y] = GRIP_LIGHT
            pix[32, y] = GRIP_DARK
        else:
            pix[30, y] = GRIP_DARK
            pix[31, y] = GRIP_LIGHT
            pix[32, y] = GRIP_STITCH
        pix[33, y] = OUTLINE

    # 4. POMMEL - Sculpted bronze ring pommel (y: 50..55)
    pix[29, 50] = OUTLINE
    pix[30, 50] = POMMEL_LIGHT
    pix[31, 50] = POMMEL_LIGHT
    pix[32, 50] = POMMEL_SHADOW
    pix[33, 50] = OUTLINE

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 51] = OUTLINE
        elif x < 31:
            pix[x, 51] = POMMEL_SPEC
        elif x == 31:
            pix[x, 51] = POMMEL_LIGHT
        else:
            pix[x, 51] = POMMEL_SHADOW

    for x in range(27, 36):
        if x in (27, 35):
            pix[x, 52] = OUTLINE
        elif x in (30, 31, 32):
            pix[x, 52] = POMMEL_CORE
        elif x < 30:
            pix[x, 52] = POMMEL_SPEC if x == 28 else POMMEL_LIGHT
        else:
            pix[x, 52] = POMMEL_SHADOW

    for x in range(27, 36):
        if x in (27, 35):
            pix[x, 53] = OUTLINE
        elif x in (30, 31, 32):
            pix[x, 53] = POMMEL_CORE
        elif x < 30:
            pix[x, 53] = POMMEL_LIGHT
        else:
            pix[x, 53] = POMMEL_SHADOW

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 54] = OUTLINE
        elif x < 31:
            pix[x, 54] = POMMEL_LIGHT
        else:
            pix[x, 54] = POMMEL_SHADOW

    pix[30, 55] = OUTLINE
    pix[31, 55] = OUTLINE
    pix[32, 55] = OUTLINE

    apply_selective_outline(img, OUTLINE)

    if output_dir:
        save_sprite_and_preview(img, "bronze_dagger", output_dir)
    return img


# ==============================================================================
# 2. STEEL DAGGER
# ==============================================================================
def forge_steel_dagger(output_dir: str = None) -> Image.Image:
    """
    Procedurally renders the Steel Dagger:
    - Polished silver-gray double-edged stiletto blade
    - Balanced crossguard with ball terminals
    - Cord wrap grip in slate/charcoal
    - Faceted diamond steel pommel
    - Selective outline: #16181F -> RGBA(22, 24, 31, 255)
    """
    img = create_canvas()
    pix = img.load()

    # Palette
    OUTLINE = (22, 24, 31, 255)        # #16181F (Slate outline)
    DEEP_SHADOW = (72, 82, 93, 255)    # #48525D
    CORE_SHADOW = (110, 123, 136, 255) # #6E7B88
    MIDTONE = (164, 178, 190, 255)     # #A4B2BE
    HIGHLIGHT = (210, 221, 230, 255)   # #D2DDE6
    SPECULAR = (240, 246, 250, 255)    # #F0F6FA

    GUARD_MAIN = (120, 132, 144, 255)  # #788490
    GUARD_SHADOW = (80, 90, 100, 255)  # #505A64
    GUARD_LIGHT = (190, 202, 214, 255)

    GRIP_DARK = (36, 32, 43, 255)      # #24202B
    GRIP_LIGHT = (56, 50, 64, 255)     # #383240
    GRIP_WRAP = (85, 78, 98, 255)

    POMMEL_LIGHT = (186, 198, 208, 255)# #BAC6D0
    POMMEL_SHADOW = (100, 112, 124, 255)

    # 1. BLADE (y: 8..34) - Razor stiletto
    pix[31, 8] = OUTLINE
    for y in [9, 10]:
        pix[30, y] = OUTLINE
        pix[31, y] = SPECULAR if y == 9 else HIGHLIGHT
        pix[32, y] = OUTLINE

    for y in [11, 12]:
        pix[29, y] = OUTLINE
        pix[30, y] = SPECULAR
        pix[31, y] = MIDTONE
        pix[32, y] = CORE_SHADOW
        pix[33, y] = OUTLINE

    for y in range(13, 35):
        pix[28, y] = OUTLINE
        if y < 16 or y % 5 == 0:
            pix[29, y] = SPECULAR
        else:
            pix[29, y] = HIGHLIGHT
        pix[30, y] = MIDTONE
        # Central fuller groove down blade
        if 14 <= y <= 32:
            pix[31, y] = CORE_SHADOW
        else:
            pix[31, y] = MIDTONE
        pix[32, y] = CORE_SHADOW
        pix[33, y] = DEEP_SHADOW
        pix[34, y] = OUTLINE

    # 2. CROSSGUARD (y: 35..38, width 15: 24..38)
    for x in range(25, 38):
        if x in (25, 37):
            pix[x, 35] = OUTLINE
        elif x in (26, 27, 28):
            pix[x, 35] = GUARD_LIGHT
        elif x in (29, 30, 31, 32):
            pix[x, 35] = GUARD_MAIN
        else:
            pix[x, 35] = GUARD_SHADOW

    for x in range(24, 39):
        if x in (24, 38):
            pix[x, 36] = OUTLINE
        elif x in (25, 26, 27):
            pix[x, 36] = GUARD_LIGHT
        elif x in (28, 29, 30, 31, 32):
            pix[x, 36] = GUARD_MAIN
        else:
            pix[x, 36] = GUARD_SHADOW

    for x in range(24, 39):
        if x in (24, 38):
            pix[x, 37] = OUTLINE
        elif x in (25, 26, 27, 28):
            pix[x, 37] = GUARD_MAIN
        else:
            pix[x, 37] = GUARD_SHADOW

    for x in range(27, 36):
        if x in (27, 35):
            pix[x, 38] = OUTLINE
        elif x < 31:
            pix[x, 38] = GUARD_MAIN
        else:
            pix[x, 38] = GUARD_SHADOW

    # 3. GRIP (y: 39..49, width 5: 29..33)
    for y in range(39, 50):
        pix[29, y] = OUTLINE
        wrap_phase = (y - 39) % 3
        if wrap_phase == 0:
            pix[30, y] = GRIP_WRAP
            pix[31, y] = GRIP_LIGHT
            pix[32, y] = GRIP_DARK
        elif wrap_phase == 1:
            pix[30, y] = GRIP_LIGHT
            pix[31, y] = GRIP_WRAP
            pix[32, y] = GRIP_DARK
        else:
            pix[30, y] = GRIP_DARK
            pix[31, y] = GRIP_LIGHT
            pix[32, y] = GRIP_WRAP
        pix[33, y] = OUTLINE

    # 4. POMMEL - Faceted steel diamond stud (y: 50..55)
    pix[29, 50] = OUTLINE
    pix[30, 50] = POMMEL_LIGHT
    pix[31, 50] = POMMEL_LIGHT
    pix[32, 50] = POMMEL_SHADOW
    pix[33, 50] = OUTLINE

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 51] = OUTLINE
        elif x < 31:
            pix[x, 51] = SPECULAR
        elif x == 31:
            pix[x, 51] = POMMEL_LIGHT
        else:
            pix[x, 51] = POMMEL_SHADOW

    for x in range(27, 36):
        if x in (27, 35):
            pix[x, 52] = OUTLINE
        elif x < 31:
            pix[x, 52] = SPECULAR
        elif x == 31:
            pix[x, 52] = POMMEL_LIGHT
        else:
            pix[x, 52] = POMMEL_SHADOW

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 53] = OUTLINE
        elif x < 31:
            pix[x, 53] = POMMEL_LIGHT
        else:
            pix[x, 53] = POMMEL_SHADOW

    for x in range(29, 34):
        if x in (29, 33):
            pix[x, 54] = OUTLINE
        elif x < 31:
            pix[x, 54] = POMMEL_LIGHT
        else:
            pix[x, 54] = POMMEL_SHADOW

    pix[30, 55] = OUTLINE
    pix[31, 55] = OUTLINE
    pix[32, 55] = OUTLINE

    apply_selective_outline(img, OUTLINE)

    if output_dir:
        save_sprite_and_preview(img, "steel_dagger", output_dir)
    return img


# ==============================================================================
# 3. ADAMANTIUM DAGGER
# ==============================================================================
def forge_adamantium_dagger(output_dir: str = None) -> Image.Image:
    """
    Procedurally renders the Adamantium Dagger:
    - Dark indestructible cyan/teal alloy
    - Razor stiletto blade with glowing cyan edge highlights
    - Swept-wing crossguard flaring upward
    - Dark obsidian grip
    - Sharp stiletto crystal shard pommel
    - Selective outline: #0D161A -> RGBA(13, 22, 26, 255)
    """
    img = create_canvas()
    pix = img.load()

    # Palette
    OUTLINE = (13, 22, 26, 255)        # #0D161A (Deep teal-black outline)
    DEEP_CORE = (8, 40, 50, 255)       # #082832
    DARK_TEAL = (12, 88, 102, 255)     # #0C5866
    VIBRANT_TEAL = (22, 158, 170, 255) # #169EAA
    GLOWING_EDGE = (40, 232, 212, 255) # #28E8D4
    APEX_NEON = (166, 255, 246, 255)   # #A6FFF6

    GUARD_BASE = (14, 80, 94, 255)     # #0E505E
    GUARD_HIGH = (30, 180, 192, 255)   # #1EB4C0
    GUARD_SHADOW = (8, 50, 62, 255)

    GRIP_OBSIDIAN = (18, 28, 32, 255)  # #121C20
    GRIP_HIGHLIGHT = (32, 50, 58, 255)

    SHARD_POMMEL = (32, 196, 186, 255) # #20C4BA
    SHARD_SHADOW = (14, 102, 112, 255)

    # 1. BLADE (y: 8..34) - Razor stiletto
    pix[31, 8] = OUTLINE
    for y in [9, 10]:
        pix[30, y] = OUTLINE
        pix[31, y] = APEX_NEON if y == 9 else GLOWING_EDGE
        pix[32, y] = OUTLINE

    for y in [11, 12]:
        pix[29, y] = OUTLINE
        pix[30, y] = APEX_NEON
        pix[31, y] = VIBRANT_TEAL
        pix[32, y] = DARK_TEAL
        pix[33, y] = OUTLINE

    for y in range(13, 35):
        pix[28, y] = OUTLINE
        if y % 4 == 0:
            pix[29, y] = APEX_NEON
        else:
            pix[29, y] = GLOWING_EDGE
        pix[30, y] = VIBRANT_TEAL
        pix[31, y] = DARK_TEAL
        pix[32, y] = DARK_TEAL
        pix[33, y] = DEEP_CORE
        pix[34, y] = OUTLINE

    # 2. SWEPT-WING GUARD (y: 35..38, width 15: 24..38)
    for x in [24, 25, 37, 38]:
        pix[x, 35] = OUTLINE
    for x in range(29, 34):
        pix[x, 35] = GUARD_BASE

    for x in range(24, 39):
        if x in (24, 38):
            pix[x, 36] = OUTLINE
        elif x in (25, 26, 27):
            pix[x, 36] = GUARD_HIGH
        elif x in (28, 29, 30, 31, 32):
            pix[x, 36] = GUARD_BASE
        else:
            pix[x, 36] = GUARD_SHADOW

    for x in range(25, 38):
        if x in (25, 37):
            pix[x, 37] = OUTLINE
        elif x < 31:
            pix[x, 37] = GUARD_BASE
        else:
            pix[x, 37] = GUARD_SHADOW

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 38] = OUTLINE
        elif x < 31:
            pix[x, 38] = GUARD_BASE
        else:
            pix[x, 38] = GUARD_SHADOW

    # 3. GRIP - Obsidian (y: 39..49, width 5: 29..33)
    for y in range(39, 50):
        pix[29, y] = OUTLINE
        phase = (y - 39) % 3
        if phase == 0:
            pix[30, y] = GRIP_HIGHLIGHT
            pix[31, y] = GRIP_OBSIDIAN
            pix[32, y] = GRIP_OBSIDIAN
        elif phase == 1:
            pix[30, y] = GRIP_OBSIDIAN
            pix[31, y] = GRIP_HIGHLIGHT
            pix[32, y] = GRIP_OBSIDIAN
        else:
            pix[30, y] = GRIP_OBSIDIAN
            pix[31, y] = GRIP_OBSIDIAN
            pix[32, y] = GRIP_HIGHLIGHT
        pix[33, y] = OUTLINE

    # 4. POMMEL - Sharp crystal shard (y: 50..55)
    pix[29, 50] = OUTLINE
    pix[30, 50] = SHARD_POMMEL
    pix[31, 50] = SHARD_POMMEL
    pix[32, 50] = SHARD_SHADOW
    pix[33, 50] = OUTLINE

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 51] = OUTLINE
        elif x < 31:
            pix[x, 51] = APEX_NEON
        elif x == 31:
            pix[x, 51] = SHARD_POMMEL
        else:
            pix[x, 51] = SHARD_SHADOW

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 52] = OUTLINE
        elif x < 31:
            pix[x, 52] = GLOWING_EDGE
        elif x == 31:
            pix[x, 52] = SHARD_POMMEL
        else:
            pix[x, 52] = SHARD_SHADOW

    for x in range(29, 34):
        if x in (29, 33):
            pix[x, 53] = OUTLINE
        elif x < 31:
            pix[x, 53] = GLOWING_EDGE
        else:
            pix[x, 53] = SHARD_SHADOW

    pix[30, 54] = OUTLINE
    pix[31, 54] = APEX_NEON
    pix[32, 54] = OUTLINE

    pix[31, 55] = OUTLINE

    apply_selective_outline(img, OUTLINE)

    if output_dir:
        save_sprite_and_preview(img, "adamantium_dagger", output_dir)
    return img


# ==============================================================================
# 4. RUNIC DAGGER
# ==============================================================================
def forge_runic_dagger(output_dir: str = None) -> Image.Image:
    """
    Procedurally renders the Runic Dagger:
    - Enchanted mythril silver blade
    - Engraved glowing sapphire mystic runes down blade center
    - Radiant sapphire star gem in crossguard socket
    - Mystic indigo grip wrap
    - Silver pommel with sapphire inlay
    - Selective outline: #0B0D18 -> RGBA(11, 13, 24, 255)
    """
    img = create_canvas()
    pix = img.load()

    # Palette
    OUTLINE = (11, 13, 24, 255)        # #0B0D18 (Midnight navy outline)
    SILVER_SHADE = (68, 78, 122, 255)  # #444E7A
    SILVER_TONE = (136, 152, 200, 255) # #8898C8
    SILVER_LIGHT = (204, 216, 244, 255)# #CCD8F4
    SPECULAR = (240, 246, 255, 255)

    RUNE_GLOW = (0, 166, 255, 255)     # #00A6FF
    RUNE_CORE = (216, 255, 255, 255)   # #D8FFFF

    SAPPHIRE_CORE = (196, 244, 255, 255)# #C4F4FF
    SAPPHIRE_BODY = (32, 152, 232, 255) # #2098E8
    SAPPHIRE_DEEP = (14, 72, 156, 255)  # #0E489C

    GUARD_SILVER = (160, 175, 210, 255)
    GUARD_SHADOW = (90, 105, 145, 255)

    GRIP_MYSTIC = (24, 24, 46, 255)     # #18182E
    GRIP_ACCENT = (48, 48, 85, 255)

    # 1. BLADE (y: 8..34)
    pix[31, 8] = OUTLINE
    for y in [9, 10]:
        pix[30, y] = OUTLINE
        pix[31, y] = SPECULAR if y == 9 else SILVER_LIGHT
        pix[32, y] = OUTLINE

    for y in [11, 12]:
        pix[29, y] = OUTLINE
        pix[30, y] = SPECULAR
        pix[31, y] = SILVER_LIGHT
        pix[32, y] = SILVER_TONE
        pix[33, y] = OUTLINE

    for y in range(13, 35):
        pix[28, y] = OUTLINE
        pix[29, y] = SPECULAR if y % 4 == 0 else SILVER_LIGHT
        pix[30, y] = SILVER_LIGHT
        pix[31, y] = SILVER_TONE
        pix[32, y] = SILVER_TONE
        pix[33, y] = SILVER_SHADE
        pix[34, y] = OUTLINE

    # Engrave glowing mystic runes down blade center (y: 14..33)
    runes = [
        # Glyph 1
        (31, 14), (32, 14), (31, 15), (32, 16),
        # Glyph 2
        (31, 19), (32, 20), (31, 21), (30, 22), (31, 22),
        # Glyph 3
        (32, 25), (31, 26), (32, 26), (31, 27), (32, 28),
        # Base glyph
        (31, 31), (32, 32), (31, 33)
    ]
    for rx, ry in runes:
        pix[rx, ry] = RUNE_CORE
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = rx + dx, ry + dy
            if (nx, ny) not in runes and 28 < nx < 34 and 8 < ny < 35:
                pix[nx, ny] = RUNE_GLOW

    # 2. CROSSGUARD with Sapphire Gem (y: 35..38, width 15: 24..38)
    for x in range(25, 38):
        if x in (25, 37):
            pix[x, 35] = OUTLINE
        elif x in (26, 27, 28):
            pix[x, 35] = SPECULAR
        elif x in (29, 30, 31, 32):
            pix[x, 35] = GUARD_SILVER
        else:
            pix[x, 35] = GUARD_SHADOW

    for x in range(24, 39):
        if x in (24, 38):
            pix[x, 36] = OUTLINE
        elif x in (25, 26, 27):
            pix[x, 36] = GUARD_SILVER
        elif x in (28, 29, 30, 31, 32):
            pix[x, 36] = GUARD_SILVER
        else:
            pix[x, 36] = GUARD_SHADOW

    for x in range(24, 39):
        if x in (24, 38):
            pix[x, 37] = OUTLINE
        elif x < 31:
            pix[x, 37] = GUARD_SILVER
        else:
            pix[x, 37] = GUARD_SHADOW

    for x in range(27, 36):
        if x in (27, 35):
            pix[x, 38] = OUTLINE
        elif x < 31:
            pix[x, 38] = GUARD_SILVER
        else:
            pix[x, 38] = GUARD_SHADOW

    # Radiant Diamond Sapphire Gem in guard center (abs(gx-31) + abs(gy-36) <= 2)
    for gy in range(35, 39):
        for gx in range(29, 34):
            dist = abs(gx - 31) + abs(gy - 36)
            if dist == 0:
                pix[gx, gy] = SAPPHIRE_CORE
            elif dist == 1:
                pix[gx, gy] = SAPPHIRE_BODY
            elif dist == 2:
                pix[gx, gy] = SAPPHIRE_DEEP

    # 3. GRIP - Mystic Indigo Wrap (y: 39..49, width 5: 29..33)
    for y in range(39, 50):
        pix[29, y] = OUTLINE
        phase = (y - 39) % 3
        if phase == 0:
            pix[30, y] = GRIP_ACCENT
            pix[31, y] = GRIP_MYSTIC
            pix[32, y] = GRIP_MYSTIC
        elif phase == 1:
            pix[30, y] = GRIP_MYSTIC
            pix[31, y] = GRIP_ACCENT
            pix[32, y] = GRIP_MYSTIC
        else:
            pix[30, y] = GRIP_MYSTIC
            pix[31, y] = GRIP_MYSTIC
            pix[32, y] = GRIP_ACCENT
        pix[33, y] = OUTLINE

    # 4. POMMEL - Silver with Sapphire Core (y: 50..55)
    pix[29, 50] = OUTLINE
    pix[30, 50] = GUARD_SILVER
    pix[31, 50] = GUARD_SILVER
    pix[32, 50] = GUARD_SHADOW
    pix[33, 50] = OUTLINE

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 51] = OUTLINE
        elif x < 31:
            pix[x, 51] = SPECULAR
        elif x == 31:
            pix[x, 51] = SAPPHIRE_CORE
        else:
            pix[x, 51] = GUARD_SHADOW

    for x in range(27, 36):
        if x in (27, 35):
            pix[x, 52] = OUTLINE
        elif x == 31:
            pix[x, 52] = SAPPHIRE_CORE
        elif x in (30, 32):
            pix[x, 52] = SAPPHIRE_BODY
        elif x < 30:
            pix[x, 52] = SPECULAR
        else:
            pix[x, 52] = GUARD_SHADOW

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 53] = OUTLINE
        elif x == 31:
            pix[x, 53] = SAPPHIRE_DEEP
        elif x < 31:
            pix[x, 53] = GUARD_SILVER
        else:
            pix[x, 53] = GUARD_SHADOW

    for x in range(29, 34):
        if x in (29, 33):
            pix[x, 54] = OUTLINE
        elif x < 31:
            pix[x, 54] = GUARD_SILVER
        else:
            pix[x, 54] = GUARD_SHADOW

    pix[30, 55] = OUTLINE
    pix[31, 55] = OUTLINE
    pix[32, 55] = OUTLINE

    apply_selective_outline(img, OUTLINE)

    if output_dir:
        save_sprite_and_preview(img, "runic_dagger", output_dir)
    return img


# ==============================================================================
# 5. DRACONIC DAGGER
# ==============================================================================
def forge_draconic_dagger(output_dir: str = None) -> Image.Image:
    """
    Procedurally renders the Draconic Dagger:
    - Obsidian volcanic blade with fiery crimson edges
    - Molten core lava vein down central fuller
    - Scorched dragon bone guard with glowing dragon eye in diamond socket
    - Dragon bone grip with molten brass bindings
    - Curved dragon fang pommel
    - Selective outline: #0E0505 -> RGBA(14, 5, 5, 255)
    """
    img = create_canvas()
    pix = img.load()

    # Palette
    OUTLINE = (14, 5, 5, 255)           # #0E0505 (Charcoal-crimson outline)
    OBSIDIAN_CORE = (42, 18, 20, 255)   # #2A1214
    OBSIDIAN_EDGE = (70, 28, 30, 255)   # #461C1E
    VOLCANIC_RED = (156, 28, 16, 255)   # #9C1C10
    CRIMSON_FLAME = (228, 64, 16, 255)  # #E44010
    BLAZING_GOLD = (255, 184, 30, 255)  # #FFB81E

    MOLTEN_VEIN_A = (255, 160, 20, 255) # #FFA014
    MOLTEN_VEIN_B = (255, 220, 50, 255) # #FFDC32

    DRAGON_BONE = (58, 28, 24, 255)     # #3A1C18
    DRAGON_BRASS = (212, 120, 20, 255)  # #D47814
    BONE_SHADOW = (32, 14, 12, 255)

    EYE_PUPIL = (35, 10, 8, 255)        # Vertical slit pupil
    EYE_IRIS = (255, 225, 60, 255)      # Glowing amber iris
    EYE_SCLERA = (228, 64, 16, 255)     # Fiery orange sclera
    EYE_CORNER = (190, 40, 10, 255)
    EYE_BASE = (160, 30, 12, 255)

    FANG_LIGHT = (232, 200, 164, 255)   # #E8C8A4
    FANG_SHADOW = (160, 128, 96, 255)

    # 1. BLADE (y: 8..34) - Volcanic obsidian with fiery edge
    pix[31, 8] = OUTLINE
    for y in [9, 10]:
        pix[30, y] = OUTLINE
        pix[31, y] = BLAZING_GOLD if y == 9 else CRIMSON_FLAME
        pix[32, y] = OUTLINE

    for y in [11, 12]:
        pix[29, y] = OUTLINE
        pix[30, y] = BLAZING_GOLD
        pix[31, y] = CRIMSON_FLAME
        pix[32, y] = VOLCANIC_RED
        pix[33, y] = OUTLINE

    for y in range(13, 35):
        pix[28, y] = OUTLINE
        # Fiery left edge
        if y % 3 == 0:
            pix[29, y] = BLAZING_GOLD
        else:
            pix[29, y] = CRIMSON_FLAME
        pix[30, y] = VOLCANIC_RED if y < 28 else OBSIDIAN_EDGE
        # Molten core vein down the blade fuller (x=31)
        if 12 <= y <= 33:
            pix[31, y] = MOLTEN_VEIN_B if y % 2 == 0 else MOLTEN_VEIN_A
        else:
            pix[31, y] = OBSIDIAN_CORE
        pix[32, y] = OBSIDIAN_CORE
        pix[33, y] = OBSIDIAN_EDGE if y < 28 else OBSIDIAN_CORE
        pix[34, y] = OUTLINE

    # 2. DRAGON BONE GUARD with Dragon Eye (y: 35..38, width 15: 24..38)
    for x in [24, 25, 37, 38]:
        pix[x, 35] = OUTLINE
    for x in range(26, 37):
        if x in (26, 27):
            pix[x, 35] = DRAGON_BRASS
        elif x in (35, 36):
            pix[x, 35] = BONE_SHADOW
        else:
            pix[x, 35] = DRAGON_BONE

    for x in range(24, 39):
        if x in (24, 38):
            pix[x, 36] = OUTLINE
        elif x in (25, 26, 27):
            pix[x, 36] = DRAGON_BRASS
        elif x in (28, 29, 30, 31, 32):
            pix[x, 36] = DRAGON_BONE
        else:
            pix[x, 36] = BONE_SHADOW

    for x in range(24, 39):
        if x in (24, 38):
            pix[x, 37] = OUTLINE
        elif x < 31:
            pix[x, 37] = DRAGON_BONE
        else:
            pix[x, 37] = BONE_SHADOW

    for x in range(27, 36):
        if x in (27, 35):
            pix[x, 38] = OUTLINE
        elif x < 31:
            pix[x, 38] = DRAGON_BONE
        else:
            pix[x, 38] = BONE_SHADOW

    # Glowing Dragon Eye in guard center
    pix[31, 35] = EYE_CORNER
    pix[30, 36] = EYE_IRIS
    pix[31, 36] = EYE_PUPIL
    pix[32, 36] = EYE_SCLERA
    pix[30, 37] = EYE_SCLERA
    pix[31, 37] = MOLTEN_VEIN_A
    pix[32, 37] = EYE_BASE
    pix[31, 38] = EYE_BASE

    # 3. GRIP - Dragon Bone with Molten Brass (y: 39..49, width 5: 29..33)
    for y in range(39, 50):
        pix[29, y] = OUTLINE
        phase = (y - 39) % 3
        if phase == 0:
            pix[30, y] = DRAGON_BRASS
            pix[31, y] = DRAGON_BONE
            pix[32, y] = BONE_SHADOW
        elif phase == 1:
            pix[30, y] = DRAGON_BONE
            pix[31, y] = DRAGON_BRASS
            pix[32, y] = BONE_SHADOW
        else:
            pix[30, y] = BONE_SHADOW
            pix[31, y] = DRAGON_BONE
            pix[32, y] = DRAGON_BRASS
        pix[33, y] = OUTLINE

    # 4. POMMEL - Dragon Tooth / Fang (y: 50..55)
    pix[29, 50] = OUTLINE
    pix[30, 50] = DRAGON_BRASS
    pix[31, 50] = DRAGON_BRASS
    pix[32, 50] = BONE_SHADOW
    pix[33, 50] = OUTLINE

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 51] = OUTLINE
        elif x < 31:
            pix[x, 51] = FANG_LIGHT
        else:
            pix[x, 51] = FANG_SHADOW

    for x in range(28, 35):
        if x in (28, 34):
            pix[x, 52] = OUTLINE
        elif x < 31:
            pix[x, 52] = FANG_LIGHT
        else:
            pix[x, 52] = FANG_SHADOW

    for x in range(29, 34):
        if x in (29, 33):
            pix[x, 53] = OUTLINE
        elif x < 31:
            pix[x, 53] = FANG_LIGHT
        else:
            pix[x, 53] = FANG_SHADOW

    pix[30, 54] = OUTLINE
    pix[31, 54] = FANG_LIGHT
    pix[32, 54] = OUTLINE

    pix[31, 55] = OUTLINE

    apply_selective_outline(img, OUTLINE)

    if output_dir:
        save_sprite_and_preview(img, "draconic_dagger", output_dir)
    return img


# ==============================================================================
# MAIN GENERATION PIPELINE
# ==============================================================================
def forge_all_daggers(output_dir: str = None):
    """Generates all 5 daggers and their 256x256 previews."""
    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(__file__))

    print(f"=== Forging 5 RPG Daggers into {output_dir} ===")
    forge_bronze_dagger(output_dir)
    forge_steel_dagger(output_dir)
    forge_adamantium_dagger(output_dir)
    forge_runic_dagger(output_dir)
    forge_draconic_dagger(output_dir)
    print("=== Successfully forged all 5 daggers and previews! ===")


if __name__ == "__main__":
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    forge_all_daggers(out_path)
