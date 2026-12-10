"""
Script utilitário para converter saídas de IA em Pixel Arts 64x64 funcionais
- Remove o fundo de chroma key (magenta/verde) via flood-fill a partir das bordas
- Preserva cores internas (ex: rubis ou detalhes avermelhados não são apagados)
- Recorta a bounding box e centraliza no canvas 64x64
- Salva a versão funcional 64x64 e uma versão de preview 256x256 (Nearest Neighbor)
"""

import sys
import os
from PIL import Image

def converter_para_pixel_art(
    imagem_entrada: str,
    arquivo_saida: str,
    tamanho_final: int = 64,
    padding: int = 4,
    gerar_preview: bool = True
):
    img = Image.open(imagem_entrada).convert("RGBA")
    w, h = img.size

    # Flood-fill a partir das bordas para detectar o fundo
    visited = bytearray(w * h)
    mask = Image.new("L", (w, h), 0)
    pixels = img.load()
    mask_pixels = mask.load()

    def is_bg(r, g, b):
        # Detecta magenta típico (#FF00FF) e variações de compressão
        return (r > 160 and b > 160 and g < 100) or (r > 200 and b > 150 and (r - g) > 75 and (b - g) > 75)

    queue = []
    # Bordas externas
    for x in range(w):
        queue.append((x, 0))
        queue.append((x, h - 1))
    for y in range(h):
        queue.append((0, y))
        queue.append((w - 1, y))

    valid_queue = []
    for x, y in queue:
        idx = y * w + x
        if not visited[idx]:
            visited[idx] = 1
            r, g, b, _ = pixels[x, y]
            if is_bg(r, g, b):
                valid_queue.append((x, y))
                mask_pixels[x, y] = 255

    head = 0
    while head < len(valid_queue):
        cx, cy = valid_queue[head]
        head += 1
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visited[nidx]:
                    visited[nidx] = 1
                    r, g, b, _ = pixels[nx, ny]
                    if is_bg(r, g, b):
                        mask_pixels[nx, ny] = 255
                        valid_queue.append((nx, ny))

    for y in range(h):
        for x in range(w):
            if mask_pixels[x, y] == 255:
                pixels[x, y] = (0, 0, 0, 0)

    bbox = img.getbbox()
    if not bbox:
        print("Erro: Imagem vazia após remoção do fundo.")
        return

    cropped = img.crop(bbox)
    cw, ch = cropped.size

    inner_target = tamanho_final - (padding * 2)
    scale = inner_target / max(cw, ch)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))

    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    res_pixels = resized.load()

    # Binarização do canal alfa para manter o outline sólido
    for y in range(nh):
        for x in range(nw):
            r, g, b, a = res_pixels[x, y]
            if a < 95:
                res_pixels[x, y] = (0, 0, 0, 0)
            else:
                res_pixels[x, y] = (r, g, b, 255)

    # Centraliza no grid final
    canvas = Image.new("RGBA", (tamanho_final, tamanho_final), (0, 0, 0, 0))
    paste_x = (tamanho_final - nw) // 2
    paste_y = (tamanho_final - nh) // 2
    canvas.paste(resized, (paste_x, paste_y), resized)
    canvas.save(arquivo_saida, "PNG")
    print(f"Salvo sprite {tamanho_final}x{tamanho_final}: {arquivo_saida}")

    if gerar_preview:
        nome_base, _ = os.path.splitext(arquivo_saida)
        preview_path = f"{nome_base}_preview_256.png"
        preview = canvas.resize((256, 256), Image.Resampling.NEAREST)
        preview.save(preview_path, "PNG")
        print(f"Salvo preview 256x256: {preview_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python converter.py <imagem_bruta.jpg/png> <saida.png>")
    else:
        converter_para_pixel_art(sys.argv[1], sys.argv[2])
