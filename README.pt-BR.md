<p align="right">
  <a href="./README.md"><img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> EN</a>
  &nbsp;·&nbsp;
  <img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> <strong>PT-BR</strong>
  &nbsp;·&nbsp;
  <a href="./README.ja.md"><img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> 日本語</a>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md"><img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> 中文</a>
</p>

# pixel-weapon-forge

**Gerador procedural de sprites de armas em pixel art 64x64 em Python + Pillow com QA automatizado rigoroso: alpha binário, contorno 1px, eixo centralizado e 38 testes unitários.**

Geradores de imagem por IA quase sempre estragam pixel art com bordas borradas semitransparentes, grades quebradas e empunhaduras desalinhadas. O **pixel-weapon-forge** gera armas RPG 64×64 determinísticas (espadas, adagas, varinhas e armas inquisitor em múltiplos tiers) e valida cada pixel com 38 testes unitários.

![pixel-weapon-forge preview](assets/preview.png)

---

## Por que Pixel Art Procedural com Testes Unitários?

Num ARPG 2D/isométrico, cada ícone de inventário e sprite equipado precisa obedecer regras rígidas: **zero pixels semitransparentes** (alpha apenas 0 ou 255), **contorno escuro consistente de 1px**, **eixo centralizado** e **previews 4× nearest-neighbor**. Tratar sprites como código determinístico garante que nenhum artefato borrado chegue à sua engine.

| Regra de Qualidade | pixel-weapon-forge | Prompts de IA para Pixel Art |
| :--- | :--- | :--- |
| **Canal Alpha** | **100% Binário** (`0` ou `255`, validado em teste) | Halos borrados (`alpha 1..254`) |
| **Grade de Pixels** | Rasterização nativa exata em `64×64` | Mixels que exigem retrabalho manual |
| **Contorno** | Contorno escuro determinístico de 1px | Bordas inconsistentes |
| **Tiers e Paletas** | Paletas paramétricas coerentes (Bronze -> Draconic) | Variação aleatória entre itens |
| **Garantia de Qualidade** | `verify_assets.py` + `test_assets.py` (**38/38 PASS**) | Revisão visual manual |

---

## Pipeline de Forja e QA

```mermaid
flowchart LR
    G["Procedural Generators\nforge_swords · forge_daggers · forge_wands · forge_inquisitor"] --> P["Pillow 64x64 Rasterizer\nBinary Alpha · 1px Outline · Centered Axis"]
    P --> V["Automated QA Gate\nverify_assets.py + unittest (38 Tests)"]
    V -->|PASS| O["Game-Ready Sprites\n*_64x64.png + 4x Nearest *_preview_256.png"]
    V -->|FAIL| X["Reject Anti-Aliasing / Off-Center / Open Contour"]
```

- **Sistema de Tiers:** Rampas compartilhadas de luz/sombra mantêm toda a família de armas coesa (`bronze`, `adamantium`, `draconic`, `apprentice`, `arcane`, `inquisitor`).
- **Saída Dupla:** Cada gerador salva o sprite final `*_64x64.png` pronto pro jogo e um preview ampliado 4× sem borrão (`*_preview_256.png`).
- **Gate Automatizado:** `verify_assets.py` e `test_assets.py` validam resolução, alpha binário, margem de segurança e integridade do contorno.

---

## Geradores e Validadores

| Script | Função |
| :--- | :--- |
| `forge_swords.py` | Gera espadas 64×64 por tier (lâmina, guarda, pomo e sombreamento) |
| `forge_daggers.py` | Gera adagas compactas e lâminas duplas |
| `forge_wands.py` | Gera varinhas mágicas com pontas luminosas |
| `forge_inquisitor.py` | Gera armas especiais de tier avançado |
| `converter.py` | Auxiliar de upscale nearest-neighbor e sprite sheets |
| `verify_assets.py` | Validador CLI rápido contra regras de produção |
| `test_assets.py` | Suíte `unittest` completa (**38 asserções**) |

---

## Início Rápido

```powershell
git clone https://github.com/scarabelotdev/pixel-weapon-forge.git
cd pixel-weapon-forge
pip install pillow

python forge_swords.py
python forge_daggers.py
python forge_wands.py
python forge_inquisitor.py

# Rodar auditoria completa (38 testes unitários)
python verify_assets.py
python -m unittest test_assets.py -v
```

---

## Criando um Novo Tier de Arma

1. Duplique um dicionário de paleta em `forge_swords.py` (`highlight`, `mid`, `shadow`, `outline`, `hilt`).
2. Execute o script para gerar `<tier>_sword_64x64.png` e o preview 256×256.
3. Rode `python verify_assets.py` para garantir zero vazamento de alpha antes de importar na Unity ou Godot.

---

## Solução de Problemas

- **`No module named 'PIL'`:** Instale o Pillow com `pip install pillow`.
- **Sprite borrado na Unity/Godot:** Configure o filtro de textura para **Point / Nearest** e desative mipmaps.

---

## Licença

Licença MIT — veja [LICENSE](LICENSE).
