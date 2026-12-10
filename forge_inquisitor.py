import os
from PIL import Image

def forge_majestic_inquisitor():
    workspace = os.path.dirname(os.path.abspath(__file__))
    base_sword_path = os.path.join(workspace, "sword_64x64.png")
    
    base_img = Image.open(base_sword_path).convert("RGBA")
    w, h = base_img.size
    
    canvas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    src = base_img.load()
    dst = canvas.load()
    
    # --- PALETTE: OSRS INQUISITOR ---
    C_OUT    = (16, 12, 18, 255)      # Deep gothic charcoal outline
    
    # Gothic Inquisitor Steel
    ST_EDGE  = (255, 255, 255, 255)   # Glint
    ST_HI    = (210, 218, 230, 255)   # Polished bevel
    ST_MID   = (135, 142, 158, 255)   # Mid steel
    ST_DARK  = (72, 76, 90, 255)      # Charcoal iron
    ST_DEEP  = (38, 40, 48, 255)      # Deep shadow iron
    
    # Ancient Holy Gold (Inquisitor)
    GD_GLINT = (255, 252, 210, 255)
    GD_HI    = (252, 212, 55, 255)
    GD_MID   = (215, 158, 25, 255)
    GD_DARK  = (148, 96, 15, 255)
    GD_DEEP  = (86, 50, 10, 255)
    
    # Ivory Inlay
    IV_HI    = (255, 255, 245, 255)
    IV_MID   = (232, 226, 210, 255)
    IV_DARK  = (175, 168, 150, 255)
    
    # Crimson Sanctum Ruby & Leather
    RD_GLINT = (255, 220, 230, 255)
    RD_HI    = (245, 40, 58, 255)
    RD_MID   = (188, 18, 35, 255)
    RD_DARK  = (122, 10, 22, 255)
    RD_DEEP  = (65, 5, 12, 255)

    # 1. Base transfer with re-shading
    for y in range(h):
        for x in range(w):
            r, g, b, a = src[x, y]
            if a > 0:
                bright = (r + g + b) / 3
                
                # Outline
                if bright < 35:
                    dst[x, y] = C_OUT
                    
                # Ruby Gem in crossguard (x: 29..33, y: 35..41)
                elif (r > 120 and g < 60 and b < 60) or (r > 140 and (r - g) > 80):
                    if bright > 150:
                        dst[x, y] = RD_GLINT
                    elif bright > 110:
                        dst[x, y] = RD_HI
                    elif bright > 70:
                        dst[x, y] = RD_MID
                    elif bright > 40:
                        dst[x, y] = RD_DARK
                    else:
                        dst[x, y] = RD_DEEP
                        
                # Gold Filigree & Ornaments (originally yellow/brass)
                elif r > 100 and g > 70 and b < 60 and (r - b) > 35:
                    if bright > 160:
                        dst[x, y] = GD_GLINT
                    elif bright > 120:
                        dst[x, y] = GD_HI
                    elif bright > 80:
                        dst[x, y] = GD_MID
                    elif bright > 50:
                        dst[x, y] = GD_DARK
                    else:
                        dst[x, y] = GD_DEEP
                        
                # Handle / Grip (y: 44..53)
                elif 44 <= y <= 53 and (28 <= x <= 35):
                    is_left = x < 32
                    if (x + y) % 3 == 0:
                        dst[x, y] = GD_HI if is_left else GD_MID
                    else:
                        dst[x, y] = RD_MID if is_left else RD_DARK
                        
                # Crossguard Iron body (y: 33..43)
                elif 33 <= y <= 43:
                    if bright > 135:
                        dst[x, y] = GD_MID
                    elif bright > 90:
                        dst[x, y] = ST_MID
                    elif bright > 55:
                        dst[x, y] = ST_DARK
                    else:
                        dst[x, y] = ST_DEEP
                        
                # Blade (y < 33)
                else:
                    is_left = x < 31
                    if is_left:
                        if bright > 150:
                            dst[x, y] = ST_EDGE if y % 3 == 0 else ST_HI
                        elif bright > 100:
                            dst[x, y] = ST_HI if x == 29 else ST_MID
                        else:
                            dst[x, y] = ST_DARK
                    elif x in (31, 32):
                        pass # Fuller inlays
                    else: # Right side
                        if bright > 120:
                            dst[x, y] = ST_MID
                        elif bright > 75:
                            dst[x, y] = ST_DARK
                        else:
                            dst[x, y] = ST_DEEP

    # 2. Sacred Inquisitor Inlays along the Fuller (x: 31, 32, y: 7..29)
    inlay_pattern = [
        # Cross 1 (Upper)
        (31, 8, GD_HI), (32, 8, GD_MID),
        (30, 9, GD_HI), (31, 9, IV_HI), (32, 9, IV_MID), (33, 9, GD_DARK),
        (31, 10, GD_HI), (32, 10, GD_MID),
        (31, 11, IV_HI), (32, 11, IV_MID),
        (31, 12, IV_MID), (32, 12, IV_DARK),
        # Cross 2 (Mid)
        (31, 15, GD_HI), (32, 15, GD_MID),
        (30, 16, GD_HI), (31, 16, IV_HI), (32, 16, IV_MID), (33, 16, GD_DARK),
        (31, 17, GD_HI), (32, 17, GD_MID),
        (31, 18, IV_HI), (32, 18, IV_MID),
        (31, 19, IV_MID), (32, 19, IV_DARK),
        # Cross 3 (Lower)
        (31, 22, GD_HI), (32, 22, GD_MID),
        (30, 23, GD_HI), (31, 23, IV_HI), (32, 23, IV_MID), (33, 23, GD_DARK),
        (31, 24, GD_HI), (32, 24, GD_MID),
        (31, 25, IV_HI), (32, 25, IV_MID),
        (31, 26, IV_MID), (32, 26, IV_DARK),
        # Base transition into guard
        (31, 28, GD_MID), (32, 28, GD_DARK),
        (31, 29, GD_DARK), (32, 29, GD_DEEP),
    ]
    for px, py, col in inlay_pattern:
        if dst[px, py][3] > 0 and dst[px, py] != C_OUT:
            dst[px, py] = col

    # 3. Quillon Finials: Inquisitor Gothic Upward Spikes (Horns)
    # The guard extends to x=20 on left, x=42 on right, at y=36..40
    # Let's seamlessly sculpt upward curved gothic holy spikes at the ends:
    
    # Left Quillon Horn (curving up from x=20, y=36 to x=18, y=32)
    # y=35: x=19, 20
    dst[19, 35] = GD_GLINT
    dst[20, 35] = GD_HI
    dst[18, 35] = C_OUT
    # y=34: x=18, 19
    dst[18, 34] = GD_GLINT
    dst[19, 34] = GD_HI
    dst[17, 34] = C_OUT
    dst[20, 34] = C_OUT
    # y=33: x=18
    dst[18, 33] = GD_GLINT
    dst[17, 33] = C_OUT
    dst[19, 33] = C_OUT
    # y=32: Spike tip at x=18
    dst[18, 32] = C_OUT

    # Right Quillon Horn (curving up from x=42, y=36 to x=44, y=32)
    # y=35: x=42, 43
    dst[42, 35] = GD_MID
    dst[43, 35] = GD_DARK
    dst[44, 35] = C_OUT
    # y=34: x=43, 44
    dst[43, 34] = GD_MID
    dst[44, 34] = GD_DARK
    dst[42, 34] = C_OUT
    dst[45, 34] = C_OUT
    # y=33: x=44
    dst[44, 33] = GD_DARK
    dst[43, 33] = C_OUT
    dst[45, 33] = C_OUT
    # y=32: Spike tip at x=44
    dst[44, 32] = C_OUT

    # Turn the cylindrical quillon finials into layered gold and charcoal steel
    # Left finial body (x: 20..22, y: 36..40)
    for fy in range(36, 41):
        dst[20, fy] = GD_GLINT if fy in (36, 37) else GD_HI
        dst[21, fy] = GD_HI if fy in (36, 37) else GD_MID
        dst[22, fy] = ST_DARK

    # Right finial body (x: 40..42, y: 36..40)
    for fy in range(36, 41):
        dst[40, fy] = ST_DARK
        dst[41, fy] = GD_MID if fy in (36, 37) else GD_DARK
        dst[42, fy] = GD_DARK if fy in (36, 37) else GD_DEEP

    # 4. Clean up blade tip (no floating pixels)
    for x in range(w):
        for y in range(0, 4):
            dst[x, y] = (0, 0, 0, 0)
    dst[31, 4] = C_OUT
    dst[32, 4] = C_OUT
    dst[30, 5] = C_OUT
    dst[33, 5] = C_OUT
    dst[31, 5] = ST_EDGE
    dst[32, 5] = ST_MID

    # 5. Facet highlight on the Inquisitor Blood Ruby
    dst[30, 37] = (255, 255, 255, 255)
    dst[31, 37] = (255, 225, 235, 255)

    # 6. Flanged Mace Pommel with ivory inlay (y: 54..60)
    dst[31, 56] = IV_HI
    dst[32, 56] = IV_MID
    dst[31, 57] = IV_MID
    dst[32, 57] = IV_DARK
    
    # Golden outer flanges on pommel
    dst[28, 56] = GD_GLINT
    dst[28, 57] = GD_HI
    dst[35, 56] = GD_MID
    dst[35, 57] = GD_DARK

    # Bottom holy spike finial
    dst[31, 58] = GD_HI
    dst[32, 58] = GD_MID
    dst[31, 59] = GD_MID
    dst[32, 59] = GD_DARK
    dst[31, 60] = C_OUT
    dst[32, 60] = C_OUT
    dst[30, 59] = C_OUT
    dst[33, 59] = C_OUT

    # Binary alpha pass (solid transparency or 255)
    for y in range(64):
        for x in range(64):
            r, g, b, a = dst[x, y]
            if a > 0:
                dst[x, y] = (r, g, b, 255)

    out_64 = os.path.join(workspace, "inquisitor_sword_64x64.png")
    out_256 = os.path.join(workspace, "inquisitor_sword_64x64_preview_256.png")
    
    canvas.save(out_64, "PNG")
    preview = canvas.resize((256, 256), Image.Resampling.NEAREST)
    preview.save(out_256, "PNG")
    print("Masterwork Inquisitor Sword generated!")

if __name__ == "__main__":
    forge_majestic_inquisitor()
