#!/usr/bin/env python3
"""
================================================================================
RPG Weapons Pixel Art Asset Verification & Preview Validation Gate
================================================================================
Exclusively checks and validates:
- 10 Weapon Sprite Files (5 Daggers, 5 Wands):
  * Existence, PNG format, 64x64 RGBA
  * Pure transparent outer perimeter: X in {0, 63} or Y in {0, 63} has alpha == 0
  * Binary alpha channel: all alpha values in {0, 255}
  * Centering and bounding box margin clearance (margin >= 2px, cx in [27.5, 35.5], cy in [24.0, 40.0])
  * Active pixel mass (non-empty, count within [150, 800])
- 10 Corresponding 256x256 Nearest-Neighbor Previews:
  * If missing: generate using Image.Resampling.NEAREST without blur
  * If existing / generated: verify 256x256 RGBA format
  * 4x Nearest-neighbor tensor block fidelity: zero variance in 4x4 blocks, identical match to 64x64 source
- Formatted summary report table
- Exit Code: 0 on success, 1 on any check failure
================================================================================
"""

import os
import sys
import argparse
from typing import Dict, List, Tuple, Any
import numpy as np
from PIL import Image

# Canonical 10 weapon definitions: (Sprite Filename, Display Name, Category)
REQUIRED_WEAPONS: List[Tuple[str, str, str]] = [
    # 5 Daggers
    ("bronze_dagger_64x64.png", "Bronze Dagger", "Dagger"),
    ("steel_dagger_64x64.png", "Steel Dagger", "Dagger"),
    ("adamantium_dagger_64x64.png", "Adamantium Dagger", "Dagger"),
    ("runic_dagger_64x64.png", "Runic Dagger", "Dagger"),
    ("draconic_dagger_64x64.png", "Draconic Dagger", "Dagger"),
    # 5 Wands
    ("apprentice_wand_64x64.png", "Apprentice Wood Wand", "Wand"),
    ("arcane_wand_64x64.png", "Arcane Wand", "Wand"),
    ("frost_wand_64x64.png", "Frost Wand", "Wand"),
    ("runic_wand_64x64.png", "Runic Wand", "Wand"),
    ("draconic_wand_64x64.png", "Draconic Wand", "Wand"),
]


def resolve_preview_path(asset_dir: str, spr_name: str) -> str:
    """
    Resolves the canonical preview image path for a given sprite filename.
    Standard: <stem>_preview_256.png (e.g. bronze_dagger_64x64_preview_256.png).
    """
    stem, _ = os.path.splitext(spr_name)
    primary_prev = os.path.join(asset_dir, f"{stem}_preview_256.png")
    if os.path.isfile(primary_prev):
        return primary_prev

    # Check secondary fallback if named without _64x64
    if stem.endswith("_64x64"):
        alt_prev = os.path.join(asset_dir, f"{stem[:-6]}_preview_256.png")
        if os.path.isfile(alt_prev):
            return alt_prev

    return primary_prev


def verify_and_ensure_preview(
    spr_img: Image.Image,
    spr_arr: np.ndarray,
    prev_path: str,
    auto_generate: bool = True
) -> Tuple[bool, str, List[str]]:
    """
    Verifies or generates the 256x256 nearest-neighbor preview image.
    Validates:
    - 256x256 dimensions and RGBA mode
    - 4x Nearest-neighbor tensor block fidelity (zero variance across 4x4 blocks, identical match to 64x64 sprite)
    """
    errors: List[str] = []
    status_label = "EXISTS"

    if not os.path.isfile(prev_path):
        if auto_generate:
            try:
                preview = spr_img.resize((256, 256), Image.Resampling.NEAREST)
                preview.save(prev_path, format="PNG")
                status_label = "GENERATED"
            except Exception as e:
                errors.append(f"Failed to generate preview at '{prev_path}': {e}")
                return False, "GEN_ERROR", errors
        else:
            errors.append(f"Preview file not found: '{os.path.basename(prev_path)}'")
            return False, "MISSING", errors

    try:
        with Image.open(prev_path) as prev_img:
            if prev_img.format != "PNG":
                errors.append(f"Preview format is '{prev_img.format}', expected 'PNG'")
            if prev_img.size != (256, 256):
                errors.append(f"Preview size is {prev_img.size}, expected (256, 256)")
            if prev_img.mode != "RGBA":
                errors.append(f"Preview mode is '{prev_img.mode}', expected 'RGBA'")

            prev_arr = np.array(prev_img)

            if prev_arr.shape != (256, 256, 4):
                errors.append(f"Preview array shape {prev_arr.shape} != (256, 256, 4)")
                return False, status_label, errors

            # Mathematical 4x Nearest-Neighbor Tensor Verification:
            # Reshape (256, 256, 4) into (64, 4, 64, 4, 4) and swap axis 1 and 2 -> (64, 64, 4, 4, 4)
            blocks = prev_arr.reshape(64, 4, 64, 4, 4).swapaxes(1, 2)
            b_min = blocks.min(axis=(2, 3))
            b_max = blocks.max(axis=(2, 3))

            # 1. Zero Internal Variance across 4x4 blocks (strictly no blur / bilinear filter)
            if not np.array_equal(b_min, b_max):
                errors.append("Preview contains blurred/antialiased pixels (4x4 blocks have non-zero variance)")

            # 2. Source Pixel Correspondence (preview 4x4 blocks match 64x64 source array)
            if not np.array_equal(b_min, spr_arr):
                errors.append("Preview blocks do not match 64x64 source sprite pixels")

    except Exception as e:
        errors.append(f"Failed to open/verify preview '{os.path.basename(prev_path)}': {e}")

    return len(errors) == 0, status_label, errors


def verify_asset(
    asset_dir: str,
    spr_name: str,
    display_name: str,
    category: str,
    auto_generate_previews: bool = True
) -> Dict[str, Any]:
    """
    Executes all verification gates for a single weapon asset.
    Returns structured verification results dictionary.
    """
    spr_path = os.path.join(asset_dir, spr_name)
    prev_path = resolve_preview_path(asset_dir, spr_name)

    result: Dict[str, Any] = {
        "display_name": display_name,
        "category": category,
        "spr_name": spr_name,
        "prev_name": os.path.basename(prev_path),
        "passed": False,
        "errors": [],
        "dimensions": None,
        "mode": None,
        "perimeter_alpha_zero": False,
        "binary_alpha": False,
        "active_pixels": 0,
        "bbox": None,
        "center": None,
        "preview_status": "NONE",
    }

    # Gate 1: Sprite Existence
    if not os.path.isfile(spr_path):
        result["errors"].append(f"Sprite file missing: '{spr_name}'")
        return result

    try:
        with Image.open(spr_path) as img:
            result["dimensions"] = img.size
            result["mode"] = img.mode

            # Gate 2: Dimensions (64, 64)
            if img.size != (64, 64):
                result["errors"].append(f"Invalid dimensions {img.size}, expected (64, 64)")

            # Gate 3: Format (PNG) and Mode (RGBA)
            if img.format != "PNG":
                result["errors"].append(f"Invalid image format '{img.format}', expected 'PNG'")
            if img.mode != "RGBA":
                result["errors"].append(f"Invalid color mode '{img.mode}', expected 'RGBA'")

            spr_arr = np.array(img)
            if spr_arr.shape != (64, 64, 4):
                result["errors"].append(f"Unexpected sprite shape: {spr_arr.shape}")
                return result

            alpha = spr_arr[..., 3]

            # Gate 4: Pure Transparent Background on Outer Perimeter
            top_max = int(alpha[0, :].max())
            bot_max = int(alpha[63, :].max())
            left_max = int(alpha[:, 0].max())
            right_max = int(alpha[:, 63].max())
            perimeter_max = max(top_max, bot_max, left_max, right_max)

            if perimeter_max == 0:
                result["perimeter_alpha_zero"] = True
            else:
                result["errors"].append(
                    f"Outer perimeter contains non-zero alpha (top={top_max}, bot={bot_max}, left={left_max}, right={right_max})"
                )

            # Gate 5: Binary Alpha Mask (only 0 and 255)
            unique_alphas = set(np.unique(alpha))
            if unique_alphas.issubset({0, 255}):
                result["binary_alpha"] = True
            else:
                result["errors"].append(
                    f"Alpha channel contains non-binary values: {sorted(list(unique_alphas))}"
                )

            # Gate 6: Non-Empty Active Pixel Count & Centering
            active_count = int(np.count_nonzero(alpha == 255))
            result["active_pixels"] = active_count

            if not (150 <= active_count <= 800):
                result["errors"].append(
                    f"Active pixel count ({active_count}) outside expected bounds [150, 800]"
                )

            bbox = img.getbbox()
            result["bbox"] = bbox
            if bbox is None:
                result["errors"].append("Sprite is completely transparent (bounding box is None)")
            else:
                min_x, min_y, max_x, max_y = bbox
                # Margins
                if min_x < 2 or min_y < 2 or max_x > 62 or max_y > 62:
                    result["errors"].append(
                        f"Sprite bounds [{min_x}, {min_y}, {max_x}, {max_y}] violate 2px perimeter clearance"
                    )

                cx = (min_x + max_x) / 2.0
                cy = (min_y + max_y) / 2.0
                result["center"] = (round(cx, 1), round(cy, 1))

                if not (27.5 <= cx <= 35.5):
                    result["errors"].append(
                        f"Horizontal center cx={cx:.1f} deviates beyond tolerance [27.5, 35.5]"
                    )
                if not (24.0 <= cy <= 40.0):
                    result["errors"].append(
                        f"Vertical center cy={cy:.1f} deviates beyond tolerance [24.0, 40.0]"
                    )

            # Gate 7: Preview Validation / Generation
            prev_ok, prev_status, prev_errs = verify_and_ensure_preview(
                img, spr_arr, prev_path, auto_generate=auto_generate_previews
            )
            result["preview_status"] = prev_status
            if not prev_ok:
                result["errors"].extend(prev_errs)

    except Exception as e:
        result["errors"].append(f"Exception during asset verification: {e}")

    result["passed"] = (len(result["errors"]) == 0)
    return result


def verify_all_assets(
    asset_dir: str,
    auto_generate_previews: bool = True
) -> Tuple[bool, List[Dict[str, Any]]]:
    """
    Verifies all 10 required weapon assets in the specified directory.
    Returns (all_passed: bool, results: list of dicts).
    """
    all_passed = True
    results: List[Dict[str, Any]] = []

    for spr_name, display_name, category in REQUIRED_WEAPONS:
        res = verify_asset(asset_dir, spr_name, display_name, category, auto_generate_previews)
        results.append(res)
        if not res["passed"]:
            all_passed = False

    return all_passed, results


def print_summary_table(results: List[Dict[str, Any]], asset_dir: str) -> None:
    """
    Prints a clear, formatted summary table showing the status of each asset.
    """
    header_sep = "=" * 105
    sub_sep = "-" * 105

    print("\n" + header_sep)
    print("RPG WEAPON ASSETS & PREVIEWS VERIFICATION REPORT")
    print(f"Directory: {os.path.abspath(asset_dir)}")
    print(header_sep)

    col_fmt = "{:<4} | {:<22} | {:<8} | {:<5} | {:<6} | {:<7} | {:<10} | {:<8} | {:<8}"
    print(col_fmt.format(
        "#", "Asset Name", "Size", "Mode", "Border", "Binary", "Center", "Preview", "Verdict"
    ))
    print(sub_sep)

    for idx, r in enumerate(results, start=1):
        num_str = f"{idx:02d}"
        name_str = r["display_name"]
        size_str = f"{r['dimensions'][0]}x{r['dimensions'][1]}" if r["dimensions"] else "MISSING"
        mode_str = r["mode"] if r["mode"] else "N/A"
        border_str = "CLEAR" if r["perimeter_alpha_zero"] else "FAIL"
        binary_str = "PASS" if r["binary_alpha"] else "FAIL"
        center_str = f"{r['center'][0]},{r['center'][1]}" if r["center"] else "N/A"
        preview_str = r["preview_status"]
        verdict_str = "PASS" if r["passed"] else "FAIL"

        print(col_fmt.format(
            num_str, name_str, size_str, mode_str, border_str, binary_str, center_str, preview_str, verdict_str
        ))

        # If failures exist, print indented error details
        if not r["passed"]:
            for err in r["errors"]:
                print(f"     -> ERROR: {err}")

    print(sub_sep)

    passed_count = sum(1 for r in results if r["passed"])
    failed_count = len(results) - passed_count
    generated_count = sum(1 for r in results if r["preview_status"] == "GENERATED")

    print(f"Summary: Total: {len(results)} | Passed: {passed_count} | Failed: {failed_count} | Previews Generated: {generated_count}")
    print(header_sep)

    if failed_count == 0:
        print("RESULT: ALL 10 ASSETS AND PREVIEWS PASSED VERIFICATION (EXIT 0)")
    else:
        print(f"RESULT: ASSET VERIFICATION FAILED WITH {failed_count} DEFECT(S) (EXIT 1)")
    print(header_sep + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Automated RPG Weapon Asset Verification Script"
    )
    parser.add_argument(
        "--dir",
        default=os.path.dirname(os.path.abspath(__file__)),
        help="Path to directory containing weapon assets (default: directory of script)"
    )
    parser.add_argument(
        "--no-auto-preview",
        action="store_true",
        help="Do not automatically generate missing 256x256 preview images"
    )
    args = parser.parse_args()

    asset_dir = os.path.abspath(args.dir)
    if not os.path.isdir(asset_dir):
        print(f"Error: Specified directory '{asset_dir}' does not exist.", file=sys.stderr)
        sys.exit(1)

    all_passed, results = verify_all_assets(
        asset_dir=asset_dir,
        auto_generate_previews=not args.no_auto_preview
    )

    print_summary_table(results, asset_dir)

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
