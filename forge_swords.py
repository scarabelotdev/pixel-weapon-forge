import os
from PIL import Image, ImageEnhance

workspace = os.path.dirname(os.path.abspath(__file__))
steel_path = os.path.join(workspace, "steel_sword_64x64.png")
iron_path = os.path.join(workspace, "sword_64x64.png")

# --- 1. ADAMANTIUM SWORD ---
# Adamantium is legendary indestructible dark metallic cyan/teal/obsidian with sharp glowing edges
img_adam = Image.open(steel_path).convert("RGBA")
pixels_adam = img_adam.load()
w, h = img_adam.size

for y in range(h):
    for x in range(w):
        r, g, b, a = pixels_adam[x, y]
        if a > 0:
            # Check if it's outline (very dark)
            brightness = (r + g + b) / 3
            if brightness < 35:
                # Keep outline black/very dark
                pixels_adam[x, y] = (15, 20, 25, 255)
            elif y < 40: # Blade & guard area
                # Check if it's handle/leather (brownish)
                if r > g and r > b and (r - b) > 20:
                    # Dark obsidian grip
                    pixels_adam[x, y] = (int(r * 0.3), int(g * 0.4), int(b * 0.5), 255)
                else:
                    # Transform gray steel into dark adamantium teal/cyan
                    # Highlight edges get vibrant glowing cyan
                    if brightness > 170:
                        pixels_adam[x, y] = (40, 240, 220, 255)
                    elif brightness > 120:
                        pixels_adam[x, y] = (20, 160, 165, 255)
                    elif brightness > 70:
                        pixels_adam[x, y] = (12, 95, 110, 255)
                    else:
                        pixels_adam[x, y] = (8, 45, 60, 255)
            elif y >= 40: # Handle and pommel
                if brightness > 70 and not (r > g and (r - b) > 20): # pommel metal
                    if brightness > 140:
                        pixels_adam[x, y] = (30, 200, 190, 255)
                    else:
                        pixels_adam[x, y] = (15, 80, 95, 255)
                else:
                    # Grip
                    pixels_adam[x, y] = (20, 30, 35, 255)

adam_path = os.path.join(workspace, "adamantium_sword_64x64.png")
img_adam.save(adam_path)
preview_adam = img_adam.resize((256, 256), Image.Resampling.NEAREST)
preview_adam.save(os.path.join(workspace, "adamantium_sword_64x64_preview_256.png"))


# --- 2. RUNIC SWORD ---
img_runic = Image.open(iron_path).convert("RGBA")
pixels_runic = img_runic.load()

for y in range(h):
    for x in range(w):
        r, g, b, a = pixels_runic[x, y]
        if a > 0:
            brightness = (r + g + b) / 3
            if brightness < 35:
                pixels_runic[x, y] = (12, 14, 25, 255)
            elif y < 35: # Blade area
                # Mythril silver with blue undertone
                nr = int(r * 0.8)
                ng = int(g * 0.9)
                nb = min(255, int(b * 1.25 + 25))
                pixels_runic[x, y] = (nr, ng, nb, 255)

# Runic Sapphire Gem in the hilt
for gy in range(35, 42):
    for gx in range(29, 34):
        if pixels_runic[gx, gy][3] > 0 and (pixels_runic[gx, gy][0] + pixels_runic[gx, gy][1] + pixels_runic[gx, gy][2]) > 50:
            dist = abs(gx - 31) + abs(gy - 38)
            if dist <= 1:
                pixels_runic[gx, gy] = (200, 250, 255, 255) # glowing core
            elif dist <= 2:
                pixels_runic[gx, gy] = (40, 190, 255, 255) # bright cyan
            else:
                pixels_runic[gx, gy] = (15, 90, 200, 255) # deep sapphire

# Ancient glowing mystic runes down blade center (x: 31-32)
runes = [
    # Rune 1
    (31, 13), (32, 13), (31, 14), (32, 15), (31, 16), (32, 16),
    # Rune 2
    (31, 19), (32, 20), (33, 20), (31, 21), (32, 22), (31, 23),
    # Rune 3
    (32, 25), (31, 26), (32, 26), (31, 27), (32, 28), (31, 29),
    # Base rune
    (31, 31), (32, 32), (31, 33)
]

for rx, ry in runes:
    if 0 <= rx < w and 0 <= ry < h:
        pixels_runic[rx, ry] = (220, 255, 255, 255)
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = rx + dx, ry + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in runes:
                if pixels_runic[nx, ny][3] > 0 and (pixels_runic[nx, ny][0] + pixels_runic[nx, ny][1] + pixels_runic[nx, ny][2]) > 60:
                    pixels_runic[nx, ny] = (0, 170, 255, 255)

runic_path = os.path.join(workspace, "runic_sword_64x64.png")
img_runic.save(runic_path)
preview_runic = img_runic.resize((256, 256), Image.Resampling.NEAREST)
preview_runic.save(os.path.join(workspace, "runic_sword_64x64_preview_256.png"))


# --- 3. DRACONIC SWORD ---
img_drac = Image.open(iron_path).convert("RGBA")
pixels_drac = img_drac.load()

for y in range(h):
    for x in range(w):
        r, g, b, a = pixels_drac[x, y]
        if a > 0:
            brightness = (r + g + b) / 3
            if brightness < 35:
                # Black outline
                pixels_drac[x, y] = (15, 6, 6, 255)
            elif y < 35: # Blade area
                # Obsidian volcanic blade with fiery edge
                if brightness > 150:
                    pixels_drac[x, y] = (255, 170, 0, 255) # Blazing fire edge
                elif brightness > 110:
                    pixels_drac[x, y] = (235, 65, 15, 255) # Crimson flame
                elif brightness > 65:
                    pixels_drac[x, y] = (130, 25, 20, 255) # Deep volcanic red
                else:
                    pixels_drac[x, y] = (42, 22, 24, 255) # Dragon scale obsidian
            else: # Guard and hilt
                if r > 100 and g > 80 and b < 50: # Gold trim -> Draconic forged brass
                    pixels_drac[x, y] = (220, 130, 20, 255)
                elif brightness > 45: # Guard iron -> Scorched dragon bone
                    pixels_drac[x, y] = (50, 28, 25, 255)

# Dragon Eye in the hilt gem (x: 29..33, y: 35..41)
for gy in range(35, 42):
    for gx in range(29, 34):
        if pixels_drac[gx, gy][3] > 0 and (pixels_drac[gx, gy][0] + pixels_drac[gx, gy][1] + pixels_drac[gx, gy][2]) > 40:
            dist_x = abs(gx - 31)
            dist_y = abs(gy - 38)
            if dist_x == 0: # Vertical slit pupil
                pixels_drac[gx, gy] = (18, 5, 0, 255)
            elif dist_x == 1:
                pixels_drac[gx, gy] = (255, 215, 0, 255) # Glowing amber iris
            else:
                pixels_drac[gx, gy] = (230, 110, 0, 255) # Outer fiery sclera

# Molten core vein down the blade fuller
for my in range(10, 34):
    if my % 2 == 0:
        pixels_drac[31, my] = (255, 120, 10, 255)
    else:
        pixels_drac[32, my] = (255, 190, 30, 255)

drac_path = os.path.join(workspace, "draconic_sword_64x64.png")
img_drac.save(drac_path)
preview_drac = img_drac.resize((256, 256), Image.Resampling.NEAREST)
preview_drac.save(os.path.join(workspace, "draconic_sword_64x64_preview_256.png"))

print("Successfully generated all 3 swords!")
