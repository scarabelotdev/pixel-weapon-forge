<p align="right">
  <img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> <strong>EN</strong>
  &nbsp;·&nbsp;
  <a href="./README.pt-BR.md"><img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> PT-BR</a>
  &nbsp;·&nbsp;
  <a href="./README.ja.md"><img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> 日本語</a>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md"><img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> 中文</a>
</p>

# pixel-weapon-forge

**Procedural 64x64 pixel-art weapon sprite generator in Python + Pillow with strict automated game-ready QA: binary alpha, crisp 1px dark outline, centered axis, and 38 unit tests.**

AI image generators routinely ruin pixel art with blurry semi-transparent edges, broken pixel grids, and inconsistent weapon grips. **pixel-weapon-forge** generates deterministic 64×64 RPG weapons (swords, daggers, wands, inquisitor blades across bronze, iron, steel, arcane, adamantium, and draconic tiers) and enforces every pixel invariant with an automated 38-test verification suite.

![pixel-weapon-forge preview](assets/preview.png)

---

## Why Procedural Pixel Art with Hard Unit Tests?

In a 2D/isometric ARPG, every inventory icon and held weapon sprite must obey strict technical constraints: **0 semi-transparent pixels** (binary alpha 0 or 255), **consistent 1px silhouette outline**, **centered pivot axis**, and **clean 4× nearest-neighbor previews**. Treating sprite generation like deterministic software engineering guarantees zero blurry artifacts ever reach your game engine.

| Constraint | pixel-weapon-forge | Generative AI Pixel Prompts |
| :--- | :--- | :--- |
| **Alpha Channel** | **100% Binary** (only `0` or `255` — verified by test) | Soft anti-aliased halos (`alpha 1..254`) |
| **Pixel Grid Fidelity** | True native `64×64` pixel rasterization | Upscaled/mixels requiring manual cleanup |
| **Silhouette Readability** | Deterministic 1px dark contour around every weapon | Inconsistent borders & muddy edges |
| **Weapon Tiers & Palettes** | Parametric material palettes (Bronze -> Draconic) | Random color drift between items |
| **Quality Assurance** | `verify_assets.py` + `test_assets.py` (**38/38 unittest PASS**) | Manual visual inspection |

---

## Forge & QA Pipeline

```mermaid
flowchart LR
    G["Procedural Generators\nforge_swords · forge_daggers · forge_wands · forge_inquisitor"] --> P["Pillow 64x64 Rasterizer\nBinary Alpha · 1px Outline · Centered Axis"]
    P --> V["Automated QA Gate\nverify_assets.py + unittest (38 Tests)"]
    V -->|PASS| O["Game-Ready Sprites\n*_64x64.png + 4x Nearest *_preview_256.png"]
    V -->|FAIL| X["Reject Anti-Aliasing / Off-Center / Open Contour"]
```

- **Material Tier System:** Shared metallic/arcane shading ramps keep every weapon family visually coherent across progression tiers (`bronze`, `adamantium`, `draconic`, `apprentice`, `arcane`, `inquisitor`).
- **Dual Output:** Every generator emits both the raw game-ready `*_64x64.png` asset and a crisp 4× nearest-neighbor `*_preview_256.png` inspection sheet.
- **Automated Gate (`verify_assets.py` & `test_assets.py`):** Programmatically checks dimensions, RGBA mode, zero partial-alpha pixels, non-empty bounds, margin safety, and outline integrity.

---

## Generators & Verification Tools

| Script | Role |
| :--- | :--- |
| `forge_swords.py` | Generates tiered 64×64 swords (blade geometry, fuller, crossguard, pommel, shading) |
| `forge_daggers.py` | Generates compact asymmetric & double-edged daggers |
| `forge_wands.py` | Generates apprentice, arcane & draconic spellcasting wands with glowing tips |
| `forge_inquisitor.py` | Generates high-tier signature inquisitor weapon sprites |
| `converter.py` | Batch nearest-neighbor upscaling and sprite-sheet helper |
| `verify_assets.py` | Fast CLI validator auditing all generated PNGs against game-ready rules |
| `test_assets.py` | Full `unittest` suite (**38 assertions**) covering alpha, bounds & proportions |

---

## Quickstart

```powershell
git clone https://github.com/scarabelotdev/pixel-weapon-forge.git
cd pixel-weapon-forge
pip install pillow

# Regenerate weapon sets
python forge_swords.py
python forge_daggers.py
python forge_wands.py
python forge_inquisitor.py

# Run full QA verification (10/10 asset checks + 38 unit tests)
python verify_assets.py
python -m unittest test_assets.py -v
```

---

## Creating Your Own Weapon Tier

1. Duplicate an existing palette dictionary inside `forge_swords.py` (define `highlight`, `mid`, `shadow`, `outline`, and `hilt` RGB tuples).
2. Run the generator script to emit `<tier>_sword_64x64.png` and `<tier>_sword_64x64_preview_256.png`.
3. Run `python verify_assets.py` to guarantee zero anti-aliasing leaks and exact pivot alignment before dropping the sprite into Unity, Godot, or Love2D.

---

## Troubleshooting

- **`ModuleNotFoundError: No module named 'PIL'`:** Install Pillow via `pip install pillow`.
- **Sprites look blurry in Unity/Godot:** Set texture import filter mode to **Point (no filter)** / **Nearest** and disable mipmaps & compression.

---

## License

MIT License — see [LICENSE](LICENSE).
