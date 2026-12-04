"""Pure-Python pixel-art engine for Mosbell Frog (0 external dependencies).

Supports:
- Deterministic RGBA/palette pixel canvas on logical 130x130 grid
- Exact integer nearest-neighbor scaling (3x -> 390x390)
- Pure-Python PNG encoder (indexed 4-bit/8-bit with tRNS or opaque, plus RGBA)
- AngelCode BMFont (.fnt + .png) generator and preview text renderer
- Circular watch bezel mask, safe-zone check, and AMOLED AOD lit-pixel audit
"""

import math
import os
import struct
import zlib

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(hex_str, alpha=255):
    s = hex_str.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), alpha)


def rgba_to_hex(rgba):
    return f"{rgba[0]:02X}{rgba[1]:02X}{rgba[2]:02X}"


class Canvas:
    def __init__(self, width, height, fill=TRANSPARENT):
        self.w = width
        self.h = height
        self.pixels = [fill] * (width * height)

    def copy(self):
        c = Canvas(self.w, self.h)
        c.pixels = list(self.pixels)
        return c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pixels[y * self.w + x]
        return TRANSPARENT

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            if color[3] == 0:
                return
            self.pixels[y * self.w + x] = color

    def set_raw(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pixels[y * self.w + x] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            row_off = yy * self.w
            for xx in range(x0, x1):
                if color[3] > 0:
                    self.pixels[row_off + xx] = color

    def rect_outline(self, x, y, w, h, color):
        self.hline(x, y, w, color)
        self.hline(x, y + h - 1, w, color)
        self.vline(x, y, h, color)
        self.vline(x + w - 1, y, h, color)

    def hline(self, x, y, length, color):
        if 0 <= y < self.h:
            for xx in range(max(0, x), min(self.w, x + length)):
                self.set(xx, y, color)

    def vline(self, x, y, length, color):
        if 0 <= x < self.w:
            for yy in range(max(0, y), min(self.h, y + length)):
                self.set(x, yy, color)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(math.floor(cx - rx)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx)))
        y0 = max(0, int(math.floor(cy - ry)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / float(ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / float(rx)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def fill_circle(self, cx, cy, r, color):
        self.fill_ellipse(cx, cy, r, r, color)

    def draw_grid(self, rows, cmap, ox=0, oy=0, flip_x=False):
        """Draw an ASCII pixel matrix onto canvas using a char -> RGBA map."""
        for ry, row in enumerate(rows):
            n = len(row)
            for rx, ch in enumerate(row):
                if ch in (" ", "."):
                    continue
                col = cmap.get(ch)
                if col is not None:
                    tx = ox + (n - 1 - rx if flip_x else rx)
                    ty = oy + ry
                    self.set(tx, ty, col)

    def blit(self, src, ox, oy):
        for sy in range(src.h):
            ty = oy + sy
            if ty < 0 or ty >= self.h:
                continue
            s_off = sy * src.w
            t_off = ty * self.w
            for sx in range(src.w):
                tx = ox + sx
                if tx < 0 or tx >= self.w:
                    continue
                c = src.pixels[s_off + sx]
                if c[3] == 255:
                    self.pixels[t_off + tx] = c
                elif c[3] > 0:
                    # Simple alpha blend (used only for preview overlays, never for game assets)
                    bg = self.pixels[t_off + tx]
                    a = c[3] / 255.0
                    ia = 1.0 - a
                    self.pixels[t_off + tx] = (
                        int(c[0] * a + bg[0] * ia),
                        int(c[1] * a + bg[1] * ia),
                        int(c[2] * a + bg[2] * ia),
                        255,
                    )

    def scale_nn(self, factor):
        """Strict integer nearest-neighbor upscale (no smoothing)."""
        if factor == 1:
            return self.copy()
        out = Canvas(self.w * factor, self.h * factor)
        for y in range(self.h):
            src_row = self.pixels[y * self.w : (y + 1) * self.w]
            expanded = []
            for p in src_row:
                expanded.extend([p] * factor)
            for fy in range(factor):
                dst_off = (y * factor + fy) * out.w
                out.pixels[dst_off : dst_off + out.w] = expanded
        return out

    def crop_tight(self, pad=0):
        min_x, min_y = self.w, self.h
        max_x, max_y = -1, -1
        for y in range(self.h):
            for x in range(self.w):
                if self.pixels[y * self.w + x][3] > 0:
                    if x < min_x:
                        min_x = x
                    if y < min_y:
                        min_y = y
                    if x > max_x:
                        max_x = x
                    if y > max_y:
                        max_y = y
        if max_x < 0:
            return Canvas(1, 1)
        x0 = max(0, min_x - pad)
        y0 = max(0, min_y - pad)
        x1 = min(self.w - 1, max_x + pad)
        y1 = min(self.h - 1, max_y + pad)
        out = Canvas(x1 - x0 + 1, y1 - y0 + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                out.set_raw(x - x0, y - y0, self.get(x, y))
        return out

    def unique_opaque_colors(self):
        seen = []
        seen_set = set()
        for p in self.pixels:
            if p[3] > 0:
                rgb = (p[0], p[1], p[2])
                if rgb not in seen_set:
                    seen_set.add(rgb)
                    seen.append(rgb)
        return seen

    def has_transparency(self):
        return any(p[3] == 0 for p in self.pixels)


def _png_chunk(chunk_type, data):
    chunk = chunk_type + data
    return struct.pack(">I", len(data)) + chunk + struct.pack(">I", zlib.crc32(chunk) & 0xFFFFFFFF)


def save_png(path, canvas, indexed=True):
    """Save Canvas to PNG. Uses indexed palette (4-bit or 8-bit) when <=256 colors and indexed=True."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    has_alpha = canvas.has_transparency()
    opaque_colors = canvas.unique_opaque_colors()
    max_indexed = 255 if has_alpha else 256

    if indexed and len(opaque_colors) <= max_indexed:
        palette = []
        color_to_idx = {}
        if has_alpha:
            palette.append((0, 0, 0))  # index 0 = transparent
            for rgb in opaque_colors:
                color_to_idx[rgb] = len(palette)
                palette.append(rgb)
        else:
            for rgb in opaque_colors:
                color_to_idx[rgb] = len(palette)
                palette.append(rgb)

        n_pal = len(palette)
        bit_depth = 4 if n_pal <= 16 else 8

        ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, bit_depth, 3, 0, 0, 0)
        plte = b"".join(struct.pack("BBB", r, g, b) for r, g, b in palette)
        trns = bytes([0] + [255] * (n_pal - 1)) if has_alpha else None

        raw_rows = bytearray()
        for y in range(canvas.h):
            raw_rows.append(0)  # filter type 0
            row_off = y * canvas.w
            if bit_depth == 8:
                for x in range(canvas.w):
                    p = canvas.pixels[row_off + x]
                    idx = 0 if (has_alpha and p[3] == 0) else color_to_idx[(p[0], p[1], p[2])]
                    raw_rows.append(idx)
            else:
                # Pack two 4-bit pixels per byte (high nibble first)
                for x in range(0, canvas.w, 2):
                    p0 = canvas.pixels[row_off + x]
                    i0 = 0 if (has_alpha and p0[3] == 0) else color_to_idx[(p0[0], p0[1], p0[2])]
                    if x + 1 < canvas.w:
                        p1 = canvas.pixels[row_off + x + 1]
                        i1 = 0 if (has_alpha and p1[3] == 0) else color_to_idx[(p1[0], p1[1], p1[2])]
                    else:
                        i1 = 0
                    raw_rows.append((i0 << 4) | i1)

        idat = zlib.compress(bytes(raw_rows), 9)
        chunks = [
            b"\x89PNG\r\n\x1a\n",
            _png_chunk(b"IHDR", ihdr),
            _png_chunk(b"PLTE", plte),
        ]
        if trns is not None:
            chunks.append(_png_chunk(b"tRNS", trns))
        chunks.append(_png_chunk(b"IDAT", idat))
        chunks.append(_png_chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(b"".join(chunks))
    else:
        # RGBA truecolor (used for multi-scene preview sheets)
        ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 6, 0, 0, 0)
        raw_rows = bytearray()
        for y in range(canvas.h):
            raw_rows.append(0)
            row_off = y * canvas.w
            for x in range(canvas.w):
                r, g, b, a = canvas.pixels[row_off + x]
                raw_rows.extend((r, g, b, a))
        idat = zlib.compress(bytes(raw_rows), 9)
        with open(path, "wb") as f:
            f.write(
                b"\x89PNG\r\n\x1a\n"
                + _png_chunk(b"IHDR", ihdr)
                + _png_chunk(b"IDAT", idat)
                + _png_chunk(b"IEND", b"")
            )


def draw_checkerboard(canvas, cell_size=6, c1=(42, 48, 45, 255), c2=(58, 66, 62, 255)):
    for y in range(canvas.h):
        cy = y // cell_size
        for x in range(canvas.w):
            cx = x // cell_size
            canvas.set_raw(x, y, c1 if ((cx + cy) & 1) == 0 else c2)


def apply_round_watch_frame(screen_canvas, bezel_pad=18, show_safe_ring=False):
    """Wrap a 390x390 screen canvas inside a realistic FR165 circular watch preview."""
    size = screen_canvas.w
    r_screen = size / 2.0
    out_size = size + bezel_pad * 2
    cx = out_size / 2.0
    cy = out_size / 2.0

    out = Canvas(out_size, out_size, fill=(14, 17, 16, 255))
    r_outer_bezel = r_screen + 12
    r_inner_rim = r_screen + 2

    for y in range(out_size):
        dy = y + 0.5 - cy
        for x in range(out_size):
            dx = x + 0.5 - cx
            dist = math.hypot(dx, dy)
            if dist <= r_screen:
                sx = x - bezel_pad
                sy = y - bezel_pad
                if 0 <= sx < size and 0 <= sy < size:
                    out.set_raw(x, y, screen_canvas.get(sx, sy))
                if show_safe_ring and abs(dist - 168.0) < 0.9:
                    if ((x + y) // 4) % 2 == 0:
                        out.set_raw(x, y, (233, 217, 135, 255))
            elif dist <= r_inner_rim:
                out.set_raw(x, y, (8, 10, 10, 255))
            elif dist <= r_outer_bezel:
                # Subtle matte bezel shading
                shade = 38 if dy < 0 else 28
                out.set_raw(x, y, (shade, shade + 2, shade + 2, 255))
            elif dist <= r_outer_bezel + 2:
                out.set_raw(x, y, (56, 60, 58, 255))
    return out


def measure_aod_lit_percent(screen_canvas):
    """Return exact percentage of non-black lit pixels inside the circular display."""
    size = screen_canvas.w
    r = size / 2.0
    cx = r
    cy = r
    total = 0
    lit = 0
    for y in range(size):
        dy = y + 0.5 - cy
        for x in range(size):
            dx = x + 0.5 - cx
            if dx * dx + dy * dy <= r * r:
                total += 1
                p = screen_canvas.get(x, y)
                if p[3] > 0 and (p[0] > 0 or p[1] > 0 or p[2] > 0):
                    lit += 1
    return (lit / float(total)) * 100.0 if total else 0.0


def measure_text_width(text, glyphs, scale=3, spacing_logical=1):
    total = 0
    for idx, ch in enumerate(text):
        g = glyphs.get(ch)
        if g is None:
            w_log = 4
        else:
            w_log = len(g[0]) if g else 4
        total += w_log * scale
        if idx < len(text) - 1:
            total += spacing_logical * scale
    return total


def draw_pixel_text(
    canvas,
    text,
    glyphs,
    x,
    y,
    color,
    scale=3,
    spacing_logical=1,
    align="left",
    shadow_color=None,
    outline_color=None,
):
    """Render bitmap pixel text directly onto a screen-resolution canvas."""
    total_w = measure_text_width(text, glyphs, scale=scale, spacing_logical=spacing_logical)
    if align == "center":
        cur_x = int(x - total_w // 2)
    elif align == "right":
        cur_x = int(x - total_w)
    else:
        cur_x = int(x)

    def _draw_pass(ox, oy, col):
        px = cur_x + ox
        for ch in text:
            g = glyphs.get(ch)
            if g is None:
                px += (4 + spacing_logical) * scale
                continue
            gw = len(g[0])
            for gy, row in enumerate(g):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        canvas.fill_rect(px + gx * scale, y + oy + gy * scale, scale, scale, col)
            px += (gw + spacing_logical) * scale

    if outline_color is not None:
        for dx, dy in ((-scale, 0), (scale, 0), (0, -scale), (0, scale)):
            _draw_pass(dx, dy, outline_color)
    if shadow_color is not None:
        _draw_pass(scale, scale, shadow_color)
    _draw_pass(0, 0, color)


def export_bmfont(base_path, face_name, glyphs, scale=3, spacing_logical=1):
    """Export an AngelCode BMFont (.fnt + .png) directly usable by Garmin Connect IQ."""
    os.makedirs(os.path.dirname(base_path), exist_ok=True)
    png_name = os.path.basename(base_path) + ".png"
    png_path = base_path + ".png"
    fnt_path = base_path + ".fnt"

    max_h_log = max(len(rows) for rows in glyphs.values())
    line_h = max_h_log * scale
    pad = scale

    # Pack characters into a compact atlas grid
    cols_per_row = 12
    items = sorted(glyphs.items(), key=lambda kv: ord(kv[0]))
    cell_w = max(len(rows[0]) for _, rows in items) * scale + pad * 2
    cell_h = line_h + pad * 2
    n_rows = (len(items) + cols_per_row - 1) // cols_per_row
    atlas_w = cols_per_row * cell_w
    atlas_h = n_rows * cell_h

    atlas = Canvas(atlas_w, atlas_h, fill=TRANSPARENT)
    char_lines = []

    white = (255, 255, 255, 255)
    for idx, (ch, rows) in enumerate(items):
        col_i = idx % cols_per_row
        row_i = idx // cols_per_row
        ox = col_i * cell_w + pad
        oy = row_i * cell_h + pad
        gw = len(rows[0]) * scale
        gh = len(rows) * scale

        for gy, rstr in enumerate(rows):
            for gx, bit in enumerate(rstr):
                if bit == "#":
                    atlas.fill_rect(ox + gx * scale, oy + gy * scale, scale, scale, white)

        xadv = gw + spacing_logical * scale
        char_lines.append(
            f"char id={ord(ch)} x={ox} y={oy} width={gw} height={gh} "
            f"xoffset=0 yoffset=0 xadvance={xadv} page=0 chnl=15"
        )

    # Add space character entry
    space_adv = (3 + spacing_logical) * scale
    char_lines.append(
        f"char id=32 x=0 y=0 width=0 height=0 xoffset=0 yoffset=0 xadvance={space_adv} page=0 chnl=15"
    )

    save_png(png_path, atlas, indexed=True)

    fnt_content = [
        f'info face="{face_name}" size={line_h} bold=0 italic=0 charset="" unicode=1 '
        f"stretchH=100 smooth=0 aa=0 padding=0,0,0,0 spacing=1,1 outline=0",
        f"common lineHeight={line_h} base={line_h} scaleW={atlas_w} scaleH={atlas_h} "
        f"pages=1 packed=0 alphaChnl=0 redChnl=4 greenChnl=4 blueChnl=4",
        f'page id=0 file="{png_name}"',
        f"chars count={len(char_lines)}",
        *char_lines,
    ]
    with open(fnt_path, "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(fnt_content) + "\n")

    return png_path, fnt_path, (atlas_w, atlas_h)
