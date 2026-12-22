"""Redesenha em português os desenhos (TIM) que tinham texto japonês.

Textos/imagens.json lista, para cada imagem original (identificada pelo MD5 dos
pixels), as áreas a redesenhar. As cores vêm da própria imagem.
"""
import hashlib, struct

# Fonte própria de 7 linhas: larga (4 colunas) e estreita (3 colunas).
W4 = {
 'A':'.##. #..# #..# #### #..# #..# #..#','B':'###. #..# #..# ###. #..# #..# ###.','C':'.### #... #... #... #... #... .###',
 'D':'###. #..# #..# #..# #..# #..# ###.','E':'#### #... #... ###. #... #... ####','F':'#### #... #... ###. #... #... #...',
 'G':'.### #... #... #.## #..# #..# .###','H':'#..# #..# #..# #### #..# #..# #..#','I':'### .#. .#. .#. .#. .#. ###',
 'J':'..## ...# ...# ...# ...# #..# .##.','K':'#..# #.#. ##.. ##.. #.#. #.#. #..#','L':'#... #... #... #... #... #... ####',
 'M':'#...# ##.## #.#.# #.#.# #...# #...# #...#','N':'#..# ##.# ##.# #.## #.## #..# #..#','O':'.##. #..# #..# #..# #..# #..# .##.',
 'P':'###. #..# #..# ###. #... #... #...','Q':'.##. #..# #..# #..# #..# #.#. .#.#','R':'###. #..# #..# ###. #.#. #..# #..#',
 'S':'.### #... #... .##. ...# ...# ###.','T':'##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..','U':'#..# #..# #..# #..# #..# #..# .##.',
 'V':'#..# #..# #..# #..# #..# .##. .##.','W':'#...# #...# #...# #.#.# #.#.# ##.## #...#','X':'#..# #..# .##. .##. .##. #..# #..#',
 'Y':'#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..','Z':'#### ...# ..#. .#.. #... #... ####',
}
W3 = {
 'A':'.#. #.# #.# ### #.# #.# #.#','B':'##. #.# #.# ##. #.# #.# ##.','C':'.## #.. #.. #.. #.. #.. .##','D':'##. #.# #.# #.# #.# #.# ##.',
 'E':'### #.. #.. ##. #.. #.. ###','F':'### #.. #.. ##. #.. #.. #..','G':'.## #.. #.. #.# #.# #.# .##','H':'#.# #.# #.# ### #.# #.# #.#',
 'I':'# # # # # # #','J':'..# ..# ..# ..# ..# #.# .#.','K':'#.# #.# ##. #.. ##. #.# #.#','L':'#.. #.. #.. #.. #.. #.. ###',
 'M':'#...# ##.## #.#.# #...# #...# #...# #...#','N':'#..# ##.# ##.# #.## #.## #..# #..#','O':'.#. #.# #.# #.# #.# #.# .#.',
 'P':'##. #.# #.# ##. #.. #.. #..','Q':'.#. #.# #.# #.# #.# ##. .##','R':'##. #.# #.# ##. #.# #.# #.#','S':'.## #.. #.. .#. ..# ..# ##.',
 'T':'### .#. .#. .#. .#. .#. .#.','U':'#.# #.# #.# #.# #.# #.# .##','V':'#.# #.# #.# #.# #.# #.# .#.','W':'#...# #...# #...# #.#.# #.#.# ##.## #...#',
 'X':'#.# #.# .#. .#. .#. #.# #.#','Y':'#.# #.# #.# .#. .#. .#. .#.','Z':'### ..# .#. .#. .#. #.. ###',
}
COMMON = {
 '0':'.#. #.# #.# #.# #.# #.# .#.','1':'.#. ##. .#. .#. .#. .#. ###','2':'##. ..# ..# .#. #.. #.. ###','3':'##. ..# ..# .#. ..# ..# ##.',
 '4':'#.# #.# #.# ### ..# ..# ..#','5':'### #.. #.. ##. ..# ..# ##.','6':'.## #.. #.. ##. #.# #.# .#.','7':'### ..# ..# .#. .#. .#. .#.',
 '8':'.#. #.# #.# .#. #.# #.# .#.','9':'.#. #.# #.# .## ..# ..# ##.','.':'. . . . . . #',',':'.. .. .. .. .. .# #.',
 '!':'# # # # # . #','?':'##. ..# ..# .#. .#. ... .#.','-':'... ... ... ### ... ... ...','/':'..# ..# .#. .#. .#. #.. #..',
 ':':'. # . . . # .','(':'.# #. #. #. #. #. .#',')':'#. .# .# .# .# .# #.','+':'... .#. .#. ### .#. .#. ...',
 '¥':'#.# #.# .#. ### .#. ### .#.','~':'.... .... .#.# #.#. .... .... ....',' ':'.. .. .. .. .. .. ..',
 '○':'..... .###. #...# #...# #...# .###. .....',"'":'# # . . . . .',
}
ACCENTS = {'Á':('A','´'),'À':('A','`'),'Â':('A','^'),'Ã':('A','~'),'É':('E','´'),'Ê':('E','^'),'Í':('I','´'),
           'Ó':('O','´'),'Ô':('O','^'),'Õ':('O','~'),'Ú':('U','´'),'Ç':('C',',')}


def glyph(c, font):
    base, mark = ACCENTS.get(c, (c, None))
    rows = (font.get(base) or COMMON[base]).split()
    w = len(rows[0])
    ink = {(x, y) for y, r in enumerate(rows) for x, v in enumerate(r) if v == '#'}
    mid = max(0, (w - 1) // 2)
    if mark == '´': ink |= {(mid + 1, -2), (mid, -1)}
    elif mark == '`': ink |= {(mid, -2), (mid + 1, -1)}
    elif mark == '^': ink |= {(mid, -2), (mid - 1 if mid else 0, -1), (mid + 1, -1)}
    elif mark == '~': ink |= {(x, -1 - (x in (0, 1))) for x in range(w)}
    elif mark == ',': ink |= {(mid + 1, 7), (mid, 8)}
    return w, ink


def layout(text, font, gap):
    ink, x = set(), 0
    for c in text:
        w, g = glyph(c, font)
        ink |= {(x + a, b) for a, b in g}
        x += w + gap
    return max(0, x - gap), ink


def fit(text, room, sx, sy, bold):
    """Escolhe a maior forma da fonte que cabe na largura disponível."""
    tries = [(W4, sx, bold, 1), (W4, sx, 0, 1), (W3, sx, bold, 1), (W3, sx, 0, 1), (W4, 1, 0, 1), (W3, 1, 0, 1), (W3, 1, 0, 0)]
    for font, s, b, gap in tries:
        w, ink = layout(text, font, gap + (1 if b else 0))
        pts = {(x * s + u + e, y * sy + v) for x, y in ink for u in range(s) for v in range(sy) for e in range(b + 1)}
        width = w * s + b
        if width <= room:
            return width, pts
    raise ValueError(f'"{text}" não cabe em {room} pontos')


def tims(data):
    i = data.find(b'\x10\x00\x00\x00')
    while i >= 0:
        flag = struct.unpack_from('<I', data, i + 4)[0] if i + 8 <= len(data) else 99
        if flag in (8, 9):
            p, n, cx, cy, cw, ch = (i + 8,) + struct.unpack_from('<IHHHH', data, i + 8)
            if n == 12 + cw * ch * 2 and cw in (16, 256) and 0 < ch <= 256:
                pals = [struct.unpack_from(f'<{cw}H', data, p + 12 + j * cw * 2) for j in range(ch)]
                p += n
                if p + 12 <= len(data):
                    n, x, y, w, h = struct.unpack_from('<IHHHH', data, p)
                    if 0 < w <= 640 and 0 < h <= 512 and n == 12 + w * 2 * h and p + n <= len(data):
                        yield p + 12, flag & 3, pals, w * (4 if flag == 8 else 2), h
        i = data.find(b'\x10\x00\x00\x00', i + 4)


def lum(c):
    return ((c & 31) * 30 + (c >> 5 & 31) * 59 + (c >> 10 & 31) * 11) * 8 // 100


def index(pal, c):
    """Índice da paleta mais próximo de uma cor [r, g, b]."""
    want = (c[0] >> 3) | (c[1] >> 3) << 5 | (c[2] >> 3) << 10
    if isinstance(pal, range):
        return want
    far = lambda i: sum(((pal[i] >> k & 31) - (want >> k & 31)) ** 2 for k in (0, 5, 10)) + (10**6 if pal[i] == 0 else 0)
    return min(range(len(pal)), key=far)


def draw(px, W, H, pal, op):
    x0, y0, w, h = op['r']
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    colour = lambda i: -60 if pal[i] == 0 else lum(pal[i])
    if not op['t']:                        # só um retângulo de cor (placa)
        for y in range(y0, y1):
            px[y][x0:x1] = [index(pal, op['bg'])] * (x1 - x0)
        return
    clear = 0 if isinstance(pal, range) else next((i for i, c in enumerate(pal) if c == 0), 0)
    before = [row[:] for row in px]
    # Fundo de cada ponto: cor, transparente, coluna ao lado, faixa repetida ou linhas acima.
    bg, back = {}, {}
    for y in range(y0, y1):
        ref = op.get('bg')
        if isinstance(ref, list):
            bg[y] = index(pal, ref)
        elif ref is not None:
            bg[y] = clear if ref < 0 else px[y][ref]
        elif 'bgxy' in op:
            bg[y] = px[op['bgxy'][1]][op['bgxy'][0]]
        elif 'tile' in op:
            bg[y] = px[y][op['tile'][0]]
        elif 'up' in op:
            bg[y] = before[y - op['up']][x0]
        else:
            bg[y] = px[y][x0 - 1 if x0 else x1]
        for x in range(x0, x1):
            if 'tile' in op:
                back[x, y] = before[y][op['tile'][0] + (x - x0) % op['tile'][1]]
            elif 'up' in op:
                back[x, y] = before[y - op['up']][x]
            else:
                back[x, y] = bg[y]
    count = {}
    rows = {y: {} for y in range(y0, y1)}
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = before[y][x]
            if v != bg[y]:
                count[v] = count.get(v, 0) + 1
                rows[y][v] = rows[y].get(v, 0) + 1
    total = sum(count.values()) or 1
    main = [i for i, n in count.items() if n >= total * 0.07] or list(count) or [clear]
    style = op.get('s', 'o')
    backs = sum(colour(v) for v in bg.values()) / len(bg)
    if style == 'p':                       # texto simples, sem contorno
        fill = max(main, key=lambda i: abs(colour(i) - backs))
        edge = None
    else:
        edge = min([i for i in main if pal[i]] or main, key=colour)
        floor = max(colour(edge) + 40, backs + 50 if backs < 90 else 0)
        if backs < 90:
            floor = max(floor, int(max((colour(i) for i in count), default=0) * 0.6))
            main = list(set(main) | {i for i in count if colour(i) > floor and count[i] >= 3})
        light = [i for i in main if colour(i) > floor] or [max(main, key=colour)]
        fill = max(light, key=lambda i: count.get(i, 0))
        if op.get('white'):
            fill = max(main, key=colour)
    if style == 'p':
        floor = 999
    given = lambda v: index(pal, v) if isinstance(v, list) else v
    fill, edge = given(op.get('fg', fill)), given(op.get('ol', edge))
    gradient = {}
    for y in range(y0, y1):
        light = [i for i in rows[y] if i in main and edge is not None and colour(i) > floor]
        gradient[y] = max(light, key=rows[y].get) if light and 'fg' not in op and not op.get('white') else fill
        if 'fg2' in op:
            t = (y - y0) / max(1, y1 - y0 - 1)
            gradient[y] = index(pal, [int(a + (b - a) * t) for a, b in zip(op['fg'], op['fg2'])])
    limit = op.get('erase')
    for y in range(y0, y1):
        for x in range(x0, x1):
            # "erase" apaga só o que for claro (>0) ou escuro (<0), preservando o desenho em volta.
            # "grey" apaga só os tons sem cor (letras), preservando pistas e rios.
            if limit == 'grey':
                c = pal[px[y][x]]
                hit = max(c & 31, c >> 5 & 31, c >> 10 & 31) - min(c & 31, c >> 5 & 31, c >> 10 & 31) <= 5
            else:
                hit = limit is None or (colour(px[y][x]) > limit if limit > 0 else colour(px[y][x]) < -limit)
            if hit:
                px[y][x] = back[x, y]
    lines = op['t'].split('\n')
    sx, sy, bold = op.get('sx', 1), op.get('sy', 1), op.get('b', 0)
    margin = 1 if style == 'o' else 0
    step = op.get('lh', 7 * sy + 3)
    block = step * (len(lines) - 1) + 7 * sy
    top = y0 + max(0, (y1 - y0 - block + 1) // 2) + op.get('dy', 0)
    for n, line in enumerate(lines):
        if not line:
            continue
        width, pts = fit(line, x1 - x0 - 2 * margin, sx, sy, bold)
        left = x0 + margin if op.get('al') == 'l' else x0 + (x1 - x0 - width) // 2
        pts = {(left + a, top + n * step + b) for a, b in pts}
        if style == 'o':
            around = {(a + u, b + v) for a, b in pts for u in (-1, 0, 1) for v in (-1, 0, 1)} - pts
        elif style == 's':
            around = {(a + 1, b + 1) for a, b in pts} - pts
        else:
            around = set()
        for a, b in around:
            if 0 <= a < W and 0 <= b < H:
                px[b][a] = edge
        for a, b in pts:
            if 0 <= a < W and 0 <= b < H:
                px[b][a] = gradient.get(b, fill)


def apply(data, spec):
    """Altera `data` (BUGER2.DAT) no lugar e devolve quantas cópias mudaram.

    Uma entrada com "par" junta a imagem da esquerda e a da direita numa só tela.
    """
    original = bytes(data)
    wanted = set(spec) | {v['par'] for v in spec.values() if 'par' in v}
    found = {}
    for offset, bpp, pals, width, height in tims(original):
        size = width // (2 if bpp == 0 else 1) * height
        key = hashlib.md5(original[offset:offset + size]).hexdigest()
        if key in wanted:
            found.setdefault(key, []).append((offset, size, bpp, max(pals, key=lambda p: len(set(p))), width, height))
    missing = [spec[k].get('id') for k in spec if k not in found or spec[k].get('par', k) not in found]
    assert not missing, f'Imagens não encontradas: {missing}'

    def pixels(key):
        offset, size, bpp, pal, width, height = found[key][0]
        raw = original[offset:offset + size]
        flat = [v for b in raw for v in (b & 15, b >> 4)] if bpp == 0 else list(raw)
        return [flat[y * width:(y + 1) * width] for y in range(height)], pal

    def store(key, px):
        flat = [v for row in px for v in row]
        done = 0
        for offset, size, bpp, *_ in found[key]:
            data[offset:offset + size] = bytes(flat[i] | flat[i + 1] << 4 for i in range(0, len(flat), 2)) if bpp == 0 else bytes(flat)
            done += 1
        return done

    done = 0
    for key, item in spec.items():
        parts = [key] + ([item['par']] if 'par' in item else [])
        images = [pixels(k) for k in parts]
        if len(parts) == 1:
            px, pal = images[0]
            for op in item['ops']:
                draw(px, len(px[0]), len(px), pal, op)
            done += store(key, px)
            continue
        # Telas em duas partes podem ter paletas diferentes: desenha em cores e reconverte.
        colours = [[[pal[v] for v in row] for row in px] for px, pal in images]
        canvas = [a + b for a, b in zip(*colours)]
        before = [row[:] for row in canvas]
        for op in item['ops']:
            draw(canvas, len(canvas[0]), len(canvas), range(65536), op)
        left = 0
        for k, (px, pal), old in zip(parts, images, colours):
            cache = {}
            for y, row in enumerate(px):
                for x in range(len(row)):
                    c = canvas[y][left + x]
                    if c != before[y][left + x]:
                        if c not in cache:
                            cache[c] = index(pal, [(c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3]) if c else pal.index(0)
                        row[x] = cache[c]
            left += len(px[0])
            done += store(k, px)
    return done
