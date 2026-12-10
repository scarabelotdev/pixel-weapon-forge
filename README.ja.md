<p align="right">
  <a href="./README.md"><img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> EN</a>
  &nbsp;·&nbsp;
  <a href="./README.pt-BR.md"><img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> PT-BR</a>
  &nbsp;·&nbsp;
  <img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> <strong>日本語</strong>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md"><img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> 中文</a>
</p>

# pixel-weapon-forge

**厳格な自動 QA（2 値アルファ・1px アウトライン・中心軸・38 ユニットテスト）を備えた Python + Pillow 製 64x64 ドット絵武器ジェネレーター。**

画像生成 AI は半透明エッジや不揃いなピクセルグリッドでドット絵を崩しがちです。**pixel-weapon-forge** は剣・短剣・杖などを 64×64 で決定論的に生成し、38 個の自動テストでゲーム投入品質を保証します。

![pixel-weapon-forge preview](assets/preview.png)

---

## なぜユニットテスト付きプロシージャル生成なのか

2D RPG の装備スプライトには **半透明ピクセルゼロ（alpha 0/255）**・**均一な 1px 輪郭**・**正確な軸合わせ** が不可欠です。コード生成＋自動検証により、にじみや位置ズレを完全に排除します。

| 品質基準 | pixel-weapon-forge | 生成 AI によるドット絵 |
| :--- | :--- | :--- |
| **アルファ値** | **完全 2 値**（0 または 255・テスト検証済） | 半透明ハローが発生 |
| **グリッド精度** | 純粋な `64×64` ピクセル描画 | ミクセル・手動修正必須 |
| **輪郭** | 決定論的 1px アウトライン | 輪郭の揺らぎ |
| **素材ティア** | パラメトリック配色（Bronze〜Draconic） | 色味のブレ |
| **品質保証** | `verify_assets.py` + `test_assets.py`（**38/38 PASS**） | 目視確認のみ |

---

## 生成＆検証パイプライン

```mermaid
flowchart LR
    G["Procedural Generators\nforge_swords · forge_daggers · forge_wands · forge_inquisitor"] --> P["Pillow 64x64 Rasterizer\nBinary Alpha · 1px Outline · Centered Axis"]
    P --> V["Automated QA Gate\nverify_assets.py + unittest (38 Tests)"]
    V -->|PASS| O["Game-Ready Sprites\n*_64x64.png + 4x Nearest *_preview_256.png"]
    V -->|FAIL| X["Reject Anti-Aliasing / Off-Center / Open Contour"]
```

- **ティア別パレット:** 複数武器種で統一された陰影設計。
- **2 種出力:** ゲーム用 `*_64x64.png` と 4 倍最近傍拡大 `*_preview_256.png` を同時出力。
- **自動 QA:** サイズ・RGBA・2 値アルファ・余白・輪郭を自動検証。

---

## スクリプト一覧

| ファイル | 役割 |
| :--- | :--- |
| `forge_swords.py` | ティア別 64×64 剣スプライト生成 |
| `forge_daggers.py` | 短剣スプライト生成 |
| `forge_wands.py` | 魔法杖スプライト生成 |
| `forge_inquisitor.py` | 上位インクイジター武器生成 |
| `converter.py` | 最近傍拡大・シート変換補助 |
| `verify_assets.py` | アセット規約チェッカー |
| `test_assets.py` | 38 件の `unittest` 検証スイート |

---

## クイックスタート

```powershell
git clone https://github.com/scarabelotdev/pixel-weapon-forge.git
cd pixel-weapon-forge
pip install pillow
python forge_swords.py
python verify_assets.py
python -m unittest test_assets.py -v
```

---

## 新しい武器ティアの追加

1. `forge_swords.py` のパレット定義を複製して配色を設定します。
2. スクリプト実行後、`python verify_assets.py` で品質ゲート通過を確認してください。

---

## トラブルシューティング

- **Unity / Godot でぼやける場合:** テクスチャフィルタを **Point / Nearest** に変更しミップマップを無効化してください。

---

## ライセンス

MIT License — 詳細は [LICENSE](LICENSE) を参照してください。
