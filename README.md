# pixel-weapon-forge

Procedural 64x64 RPG weapon sprite generator written in Python + Pillow, paired with a 38-test verification suite enforcing binary alpha (0 or 255 only), 1px dark outlines, bounding margins, and centered axes.

![pixel-weapon-forge sprites](assets/preview.png)

## Generators & QA

- `forge_swords.py` — tiered 64x64 swords (blade geometry, fuller, crossguard, pommel)
- `forge_daggers.py` — compact single- and double-edged daggers
- `forge_wands.py` — apprentice, arcane, and draconic wands
- `forge_inquisitor.py` — high-tier inquisitor weapon set
- `converter.py` — 4x nearest-neighbor preview upscaler (`*_preview_256.png`)
- `verify_assets.py` — checks RGBA mode, exact `64x64` dimensions, zero partial alpha (`1..254`), non-empty bounds, and outline integrity
- `test_assets.py` — `unittest` suite (38 tests, run on CI)

## Usage

```powershell
git clone https://github.com/scarabelotdev/pixel-weapon-forge.git
cd pixel-weapon-forge
pip install -r requirements.txt

python forge_swords.py
python forge_daggers.py
python forge_wands.py
python forge_inquisitor.py

python verify_assets.py
python -m unittest test_assets.py -v
```

When importing `*_64x64.png` into Unity or Godot, set texture filtering to **Point / Nearest** and disable mipmaps and lossy compression.

## License

MIT — see [LICENSE](LICENSE).
