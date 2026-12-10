<p align="right">
  <a href="./README.md"><img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> EN</a>
  &nbsp;·&nbsp;
  <a href="./README.pt-BR.md"><img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> PT-BR</a>
  &nbsp;·&nbsp;
  <a href="./README.ja.md"><img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> 日本語</a>
  &nbsp;·&nbsp;
  <img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> <strong>中文</strong>
</p>

# pixel-weapon-forge

**基于 Python + Pillow 的 64x64 像素武器程序化生成器，内置严格自动化质检：纯二值透明通道、1px 清晰描边、居中轴线与 38 项单元测试。**

AI 绘图常常产生半透明模糊边缘与错位像素网格。**pixel-weapon-forge** 用代码确定性生成 64×64 RPG 武器（剑、匕首、法杖、审判官武器等），并通过 38 项自动化单元测试确保每一张图都可直接进引擎。

![pixel-weapon-forge preview](assets/preview.png)

---

## 为什么用代码 + 单元测试生成像素武器？

2D RPG 装备图标要求 **零半透明像素（Alpha 仅 0/255）**、**统一 1px 暗色轮廓** 与 **居中枢轴**。把精灵生成工程化后，批量产出多阶级武器既统一又零瑕疵。

| 质量指标 | pixel-weapon-forge | AI 生成像素图 |
| :--- | :--- | :--- |
| **透明通道** | **100% 二值 Alpha**（仅 0 或 255，测试校验） | 常带半透明锯齿光晕 |
| **像素网格** | 原生 `64×64` 精确栅格化 | 混杂像素，需人工修图 |
| **轮廓线** | 确定性 1px 暗色描边 | 边缘松散不一致 |
| **材质阶级** | 参数化色板（Bronze -> Draconic） | 同系列配色漂移 |
| **质量门禁** | `verify_assets.py` + `test_assets.py`（**38/38 通过**） | 仅靠肉眼排查 |

---

## 生成与质检管线

```mermaid
flowchart LR
    G["Procedural Generators\nforge_swords · forge_daggers · forge_wands · forge_inquisitor"] --> P["Pillow 64x64 Rasterizer\nBinary Alpha · 1px Outline · Centered Axis"]
    P --> V["Automated QA Gate\nverify_assets.py + unittest (38 Tests)"]
    V -->|PASS| O["Game-Ready Sprites\n*_64x64.png + 4x Nearest *_preview_256.png"]
    V -->|FAIL| X["Reject Anti-Aliasing / Off-Center / Open Contour"]
```

- **材质色阶系统：** 共享金属与奥术高光/阴影梯度，跨武器类型风格高度一致。
- **双份输出：** 同时输出游戏用 `*_64x64.png` 与 4 倍邻近放大预览 `*_preview_256.png`。
- **自动门禁：** `verify_assets.py` 与 `test_assets.py` 检查尺寸、Alpha、边界与轮廓完整性。

---

## 脚本清单

| 文件 | 作用 |
| :--- | :--- |
| `forge_swords.py` | 生成多阶级 64×64 长剑 |
| `forge_daggers.py` | 生成多阶级匕首 |
| `forge_wands.py` | 生成学徒/奥术/龙纹法杖 |
| `forge_inquisitor.py` | 生成高阶审判官武器 |
| `converter.py` | 邻近放大与图集辅助工具 |
| `verify_assets.py` | 快速 CLI 资源合规校验 |
| `test_assets.py` | 38 项 `unittest` 自动化测试套件 |

---

## 快速开始

```powershell
git clone https://github.com/scarabelotdev/pixel-weapon-forge.git
cd pixel-weapon-forge
pip install pillow
python forge_swords.py
python verify_assets.py
python -m unittest test_assets.py -v
```

---

## 自定义武器阶级

1. 在 `forge_swords.py` 中复制一个材质色板字典并修改 RGB 色值。
2. 运行生成脚本并执行 `python verify_assets.py` 验证通过后导入 Unity 或 Godot。

---

## 常见问题

- **导入 Unity/Godot 后发糊：** 将纹理过滤设为 **Point / Nearest** 并关闭 Mipmap 与压缩。

---

## 许可证

MIT 协议 — 详见 [LICENSE](LICENSE)。
