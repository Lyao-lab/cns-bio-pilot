#!/usr/bin/env python
"""render_slides.py — faithful pptx -> PNG previews (E3, E5 input).

Renders each slide from the pptx geometry with true point sizes,
PARAGRAPH-LEVEL layout (each paragraph wrapped at the TEXTBOX width with its
own size/bold/italic/color/alignment and space_after), autoshape fills/borders
(rounded rectangles) and block arrows, italic captions in grey.
Font-size inflation (fs*100/72) or canvas-edge wrapping manufactures
phantom caption clipping — this renderer exists to prevent that.

2026-11-11 fix: previous version merged multi-paragraph textboxes into one
run-on line (text.split() ate newlines) and skipped autoshape fill/line, so
flow diagrams and separated bullets "disappeared" in previews and the visual
gate misjudged correct decks (P0 false positives).

Usage: python render_slides.py deck.pptx /tmp/preview_dir
Output: <dir>/slide_NN.png (100 dpi).
"""
import io
import os
import sys

from PIL import Image, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrow

_FDIR = matplotlib.get_data_path() + '/fonts/ttf/'
_FONTS = {}
SCALE = 10


def _font(px, italic, bold=False):
    key = (px, italic, bold)
    if key not in _FONTS:
        name = ('DejaVuSans-BoldOblique.ttf' if italic else
                'DejaVuSans-Bold.ttf') if bold else (
            'DejaVuSans-Oblique.ttf' if italic else 'DejaVuSans.ttf')
        _FONTS[key] = ImageFont.truetype(_FDIR + name, max(int(px), 1))
    return _FONTS[key]


def wrap_box(text, fs, w_in, italic, bold=False):
    f = _font(fs * SCALE, italic, bold)
    limit = w_in * 72 * SCALE
    lines, cur = [], ''
    for tok in text.split():
        cand = tok if not cur else cur + ' ' + tok
        if f.getlength(cand) <= limit or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = tok
    lines.append(cur)
    return '\n'.join(lines)


def _para_style(p):
    sizes = [r.font.size.pt for r in p.runs if r.font.size]
    fs = p.font.size.pt if p.font.size else (max(sizes) if sizes else 12)
    bold = bool(p.font.bold) or any(bool(r.font.bold) for r in p.runs)
    italic = bool(p.font.italic) or any(bool(r.font.italic) for r in p.runs)
    color = '#333333'
    for src in [p.font] + [r.font for r in p.runs]:
        try:
            if src.color and src.color.rgb:
                color = '#' + str(src.color.rgb)
                break
        except Exception:
            pass
    align = p.alignment
    space_after = p.space_after.pt if p.space_after else 6.0
    return fs, bold, italic, color, align, space_after


def _shape_colors(shp):
    fill = None
    line = None
    lw = 0.8
    try:
        if shp.fill.type is not None and str(shp.fill.type) == 'SOLID (1)':
            fill = '#' + str(shp.fill.fore_color.rgb)
    except Exception:
        pass
    try:
        if shp.line.fill.type is not None and str(shp.line.fill.type) == 'SOLID (1)':
            line = '#' + str(shp.line.color.rgb)
            if shp.line.width:
                lw = shp.line.width.pt
    except Exception:
        pass
    return fill, line, lw


def _draw_text_block(ax, shp, x, y, w, h, H, center_vert=False):
    paras = [p for p in shp.text_frame.paragraphs]
    rendered = []
    for p in paras:
        txt = ''.join(r.text for r in p.runs) if p.runs else p.text
        fs, bold, italic, color, align, space_after = _para_style(p)
        if not txt.strip():
            rendered.append((None, fs * 1.3 / 72 + space_after / 72))
            continue
        wrapped = wrap_box(txt, fs, max(w - 0.08, 0.5), italic, bold)
        nlines = wrapped.count('\n') + 1
        rendered.append(((wrapped, fs, bold, italic, color, align),
                         nlines * fs * 1.3 / 72 + space_after / 72))
    total = sum(hh for _, hh in rendered)
    cursor = (H - y - h / 2 + total / 2) if center_vert else (H - y - 0.02)
    for item, hh in rendered:
        if item is None:
            cursor -= hh
            continue
        wrapped, fs, bold, italic, color, align = item
        if align is not None and str(align) == 'CENTER (2)':
            ax.text(x + w / 2, cursor, wrapped, fontsize=fs, ha='center',
                    va='top', zorder=3, fontweight='bold' if bold else 'normal',
                    style='italic' if italic else 'normal', color=color,
                    linespacing=1.3)
        else:
            ax.text(x + 0.04, cursor, wrapped, fontsize=fs, ha='left',
                    va='top', zorder=3, fontweight='bold' if bold else 'normal',
                    style='italic' if italic else 'normal', color=color,
                    linespacing=1.3)
        cursor -= hh


def main():
    pptx = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/ppt_png_v2'
    os.makedirs(out, exist_ok=True)
    prs = Presentation(pptx)
    EMU_IN = 914400.0
    W = prs.slide_width / EMU_IN
    H = prs.slide_height / EMU_IN
    for i, slide in enumerate(prs.slides):
        fig = plt.figure(figsize=(W, H), dpi=100)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis('off')
        fig.patch.set_facecolor('white')
        for shp in slide.shapes:
            x = shp.left / EMU_IN
            y = shp.top / EMU_IN
            w = shp.width / EMU_IN
            h = shp.height / EMU_IN
            if shp.shape_type == MSO_SHAPE_TYPE.PICTURE:
                img = Image.open(io.BytesIO(shp.image.blob))
                ax.imshow(img, extent=(x, x + w, H - (y + h), H - y),
                          aspect='auto', interpolation='bilinear', zorder=2)
                continue
            is_auto = shp.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE
            if is_auto:
                fill, line, lw = _shape_colors(shp)
                name = (shp.name or '').lower()
                if 'arrow' in name:
                    ax.add_patch(FancyArrow(x, H - y - h / 2, w, 0,
                                            width=h * 0.45, head_width=h * 0.95,
                                            head_length=min(w * 0.55, 0.16),
                                            length_includes_head=True,
                                            facecolor=fill or '#3D7AAB',
                                            edgecolor='none', zorder=2))
                else:
                    ax.add_patch(FancyBboxPatch(
                        (x, H - y - h), w, h,
                        boxstyle='round,pad=0.0,rounding_size=0.08',
                        facecolor=fill or 'white',
                        edgecolor=line or 'none', linewidth=lw, zorder=2))
            if shp.has_text_frame and shp.text_frame.text.strip():
                _draw_text_block(ax, shp, x, y, w, h, H, center_vert=is_auto)
        fig.savefig(f'{out}/slide_{i + 1:02d}.png', dpi=100)
        plt.close(fig)
    print('done ->', out)


if __name__ == '__main__':
    main()
