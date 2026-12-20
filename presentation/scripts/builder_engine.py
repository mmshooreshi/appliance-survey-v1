#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Builder Engine for Ilia's (Amirhossein Ebadi) TUMS Orthodontic Thesis Defense Presentation.
Minimal, formal, academic aesthetic with BiDi-safe Persian RTL typography,
clean hairline dividers, refined cards, RTL tables, metric badges, and presenter notes.
"""
import glob
import os
import subprocess
from PIL import Image
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Inches, Pt

# Canonical Paths
PRES_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(PRES_DIR)
PPTX_PATH = os.path.join(PRES_DIR, "Thesis_Defense_Presentation_Ebadi.pptx")
PDF_PATH = os.path.join(PRES_DIR, "Thesis_Defense_Presentation_Ebadi.pdf")
SLIDES_IMG_DIR = os.path.join(PRES_DIR, "slides_preview")
ASSETS_DIR = os.path.join(PRES_DIR, "assets_and_backgrounds")
CLEAN_FIG_DIR = os.path.join(PROJECT_ROOT, "thesis", "01_thesis_ilia", "data_and_figures", "clean_v16")
EXPORT_FIG_DIR = os.path.join(PROJECT_ROOT, "exports", "figures")

# Minimal & Formal Color Palette (harmonized with clean_v16 orthodontic charts)
NAVY = RGBColor(15, 34, 56)          # #0F2238 — Primary titles & emphasis
SLATE_BLUE = RGBColor(29, 66, 106)   # #1D426A — Accent (matches Clear Aligner chart)
CERAMIC_RED = RGBColor(168, 72, 72)  # #A84848 — Subtle secondary accent (Ceramic chart)
METAL_GRAY = RGBColor(100, 116, 139) # #64748B — Neutral muted / Metallic chart
CHARCOAL = RGBColor(45, 55, 72)      # #2D3748 — Body text
MUTED = RGBColor(100, 116, 139)      # #64748B — Metadata, captions, page numbers
BLACK = RGBColor(15, 23, 42)         # #0F172A
WHITE = RGBColor(255, 255, 255)      # #FFFFFF
LINE_SLATE = RGBColor(203, 213, 225) # #CBD5E1 — Minimal hairline divider
CARD_BORDER = RGBColor(220, 228, 236)# #DCE4EC — Subtle card border
TABLE_HEADER_BG = RGBColor(232, 238, 245)
TABLE_ALT_BG = RGBColor(248, 250, 252)
SOFT_BLUE_BG = RGBColor(240, 245, 250)

# Typography (matches Zahra's proven RTL rendering)
FONT_TITLE = "Estedad"
FONT_BODY = "Estedad Light"

# Backgrounds
BG_SLIDE1 = os.path.join(ASSETS_DIR, "slide_1_background.png")
BG_SLIDE2 = os.path.join(ASSETS_DIR, "slide_2_toc_background.jpg")
BG_SLIDEN = os.path.join(ASSETS_DIR, "slide_n_background.png")
BG_CLOSING = os.path.join(ASSETS_DIR, "closing_background.png")
TUMS_LOGO = os.path.join(ASSETS_DIR, "tums_logo.png")


def to_fa(num):
    fa_digits = "۰۱۲۳۴۵۶۷۸۹"
    en_digits = "0123456789"
    s = str(num)
    for en, fa in zip(en_digits, fa_digits):
        s = s.replace(en, fa)
    return s.replace(".", "٫")


def _apply_run_cs(r, font_name):
    rPr = r._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        existing = rPr.find(f"{{{rPr.nsmap['a']}}}{tag.split(':')[1]}")
        if existing is not None:
            rPr.remove(existing)
    ea = parse_xml(f'<a:ea {nsdecls("a")} typeface="{font_name}"/>')
    cs = parse_xml(f'<a:cs {nsdecls("a")} typeface="{font_name}"/>')
    rPr.append(ea)
    rPr.append(cs)


def apply_rtl(
    paragraph,
    font_name=FONT_BODY,
    font_size=16,
    color=CHARCOAL,
    bold=False,
    align=PP_ALIGN.RIGHT,
    space_after=10,
    line_spacing=1.35,
):
    pPr = paragraph._p.get_or_add_pPr()
    pPr.set("rtl", "1")
    paragraph.alignment = align
    paragraph.line_spacing = line_spacing
    paragraph.space_after = Pt(space_after)
    for r in paragraph.runs:
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.color.rgb = color
        r.font.bold = bold
        _apply_run_cs(r, font_name)


def set_background(slide, bg_path):
    if os.path.exists(bg_path):
        pic = slide.shapes.add_picture(
            bg_path, Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5)
        )
        slide.shapes._spTree.remove(pic._element)
        slide.shapes._spTree.insert(2, pic._element)
        return pic
    return None


def add_proportional_picture(slide, path, left, top, width=None, height=None):
    if not os.path.exists(path):
        print(f"[WARN] Missing image: {path}")
        return None
    with Image.open(path) as img:
        orig_w, orig_h = img.size
    target_aspect = orig_w / orig_h

    if width is not None and height is None:
        return slide.shapes.add_picture(path, left, top, width=width)
    elif height is not None and width is None:
        return slide.shapes.add_picture(path, left, top, height=height)
    elif width is not None and height is not None:
        w_emu = float(width)
        h_emu = float(height)
        box_aspect = w_emu / h_emu
        if target_aspect > box_aspect:
            calc_w = int(w_emu)
            calc_h = int(w_emu / target_aspect)
            calc_top = int(float(top) + (h_emu - calc_h) / 2)
            return slide.shapes.add_picture(path, int(left), calc_top, width=calc_w)
        else:
            calc_h = int(h_emu)
            calc_w = int(h_emu * target_aspect)
            calc_left = int(float(left) + (w_emu - calc_w) / 2)
            return slide.shapes.add_picture(path, calc_left, int(top), height=calc_h)
    return slide.shapes.add_picture(path, left, top)


def add_title(slide, text, subtitle=None, left=0.95, width=11.433):
    """Minimal formal slide title with ultra-thin slate hairline divider."""
    if subtitle:
        tb_k = slide.shapes.add_textbox(Inches(left), Inches(0.42), Inches(width), Inches(0.32))
        tf_k = tb_k.text_frame
        tf_k.margin_top = tf_k.margin_bottom = tf_k.margin_left = tf_k.margin_right = 0
        pk = tf_k.paragraphs[0]
        pk.text = subtitle
        apply_rtl(pk, font_name=FONT_TITLE, font_size=11.5, color=SLATE_BLUE, bold=True, space_after=0, line_spacing=1.1)

    tb = slide.shapes.add_textbox(Inches(left), Inches(0.70 if subtitle else 0.62), Inches(width), Inches(0.72))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
    p = tf.paragraphs[0]
    p.text = text
    apply_rtl(p, font_name=FONT_TITLE, font_size=22.5, color=NAVY, bold=True, space_after=0, line_spacing=1.2)

    line_y = 1.44
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(line_y), Inches(width), Inches(0.014))
    line.fill.solid()
    line.fill.fore_color.rgb = LINE_SLATE
    line.line.fill.background()

    # Small refined right-aligned accent segment on the hairline
    accent_w = 1.4
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left + width - accent_w), Inches(line_y - 0.005), Inches(accent_w), Inches(0.024)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = SLATE_BLUE
    accent.line.fill.background()
    return tb


def add_page_number(slide, slide_num, total_slides=None):
    tb = slide.shapes.add_textbox(Inches(0.95), Inches(6.82), Inches(1.8), Inches(0.35))
    tf = tb.text_frame
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
    p = tf.paragraphs[0]
    p.text = to_fa(slide_num)
    apply_rtl(p, font_name=FONT_BODY, font_size=12, color=MUTED, bold=False, align=PP_ALIGN.LEFT, space_after=0)


def add_bullet_runs(
    tf,
    runs,
    font_name=FONT_BODY,
    font_size=15.5,
    color=CHARCOAL,
    space_after=12,
    line_spacing=1.38,
    bullet_char="• ",
    bullet_color=SLATE_BLUE,
):
    if len(tf.paragraphs) == 1 and tf.paragraphs[0].text == "":
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pPr.set("rtl", "1")
    p.alignment = PP_ALIGN.RIGHT
    p.line_spacing = line_spacing
    p.space_after = Pt(space_after)

    if bullet_char:
        r_b = p.add_run()
        r_b.text = bullet_char
        r_b.font.name = FONT_TITLE
        r_b.font.size = Pt(font_size)
        r_b.font.color.rgb = bullet_color
        r_b.font.bold = True
        _apply_run_cs(r_b, FONT_TITLE)

    for item in runs:
        if isinstance(item, str):
            t, b, u, c = item, False, False, color
        elif len(item) == 2:
            t, b = item
            u, c = False, (NAVY if b else color)
        elif len(item) == 3:
            t, b, u = item
            c = NAVY if b else color
        else:
            t, b, u, c = item

        r = p.add_run()
        r.text = t
        f_name = FONT_TITLE if b else font_name
        r.font.name = f_name
        r.font.size = Pt(font_size)
        r.font.color.rgb = c
        r.font.bold = b
        r.font.underline = u
        _apply_run_cs(r, f_name)
    return p


def add_card_box(slide, left, top, width, height, bg_color=WHITE, border_color=CARD_BORDER, corner_radius=0.02):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    try:
        card.adjustments[0] = corner_radius
    except Exception:
        pass
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(0.9)
    else:
        card.line.fill.background()
    card.shadow.inherit = False
    return card


def add_stat_card(slide, left, top, width, height, main_stat, label_text, sub_text=None, accent_color=SLATE_BLUE, bg_color=WHITE):
    """Minimal formal KPI card with thin top border highlight."""
    card = add_card_box(slide, left, top, width, height, bg_color=bg_color, border_color=CARD_BORDER, corner_radius=0.03)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left + Inches(0.18), top, width - Inches(0.36), Inches(0.045))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent_color
    bar.line.fill.background()

    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.12)
    tf.margin_bottom = Inches(0.10)

    p1 = tf.paragraphs[0]
    p1.text = main_stat
    apply_rtl(p1, font_name=FONT_TITLE, font_size=26, color=accent_color, bold=True, align=PP_ALIGN.CENTER, space_after=4, line_spacing=1.05)

    p2 = tf.add_paragraph()
    p2.text = label_text
    apply_rtl(p2, font_name=FONT_TITLE, font_size=13.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER, space_after=(2 if sub_text else 0), line_spacing=1.15)

    if sub_text:
        p3 = tf.add_paragraph()
        p3.text = sub_text
        apply_rtl(p3, font_name=FONT_BODY, font_size=11.0, color=MUTED, bold=False, align=PP_ALIGN.CENTER, space_after=0, line_spacing=1.15)
    return card


def _set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    """Minimal APA-style horizontal-only table borders via XML."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        el = tcPr.find(f"{{{tcPr.nsmap['a']}}}{tag.split(':')[1]}")
        if el is not None:
            tcPr.remove(el)

    def _ln(name, spec):
        if spec is None:
            return parse_xml(f'<a:{name} {nsdecls("a")} w="0"><a:noFill/></a:{name}>')
        color_hex, w_emu = spec
        return parse_xml(
            f'<a:{name} {nsdecls("a")} w="{w_emu}" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill>'
            f'</a:{name}>'
        )

    tcPr.append(_ln("lnL", left))
    tcPr.append(_ln("lnR", right))
    tcPr.append(_ln("lnT", top))
    tcPr.append(_ln("lnB", bottom))


def create_academic_rtl_table(slide, left, top, width, height, headers, rows, col_widths=None, font_size=11.5):
    """Clean APA-style 3-line RTL academic table."""
    n_cols = len(headers)
    n_rows = len(rows) + 1

    tbl_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    tbl = tbl_shape.table

    # Remove default PowerPoint table style shading clutter
    tblPr = tbl._tbl.tblPr
    tblPr.attrib.pop("bandRow", None)
    tblPr.attrib.pop("firstRow", None)

    if col_widths and len(col_widths) == n_cols:
        for logical_idx, w in enumerate(col_widths):
            pptx_idx = (n_cols - 1) - logical_idx
            tbl.columns[pptx_idx].width = w

    for logical_idx, h_text in enumerate(headers):
        pptx_idx = (n_cols - 1) - logical_idx
        cell = tbl.cell(0, pptx_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = TABLE_HEADER_BG
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.06)
        cell.margin_bottom = Inches(0.06)
        _set_cell_borders(cell, top=("0F2238", 19050), bottom=("1D426A", 12700))
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        apply_rtl(p, font_name=FONT_TITLE, font_size=font_size + 0.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER, space_after=0, line_spacing=1.15)

    for r_idx, row in enumerate(rows):
        is_last = r_idx == len(rows) - 1
        is_even = r_idx % 2 == 0
        for logical_idx, val in enumerate(row):
            pptx_idx = (n_cols - 1) - logical_idx
            cell = tbl.cell(r_idx + 1, pptx_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if is_even else TABLE_ALT_BG
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.05)
            cell.margin_bottom = Inches(0.05)
            _set_cell_borders(
                cell,
                bottom=("0F2238", 19050) if is_last else ("E2E8F0", 6350),
            )
            p = cell.text_frame.paragraphs[0]
            text_val = str(val)
            is_bold = False
            if text_val.startswith("**") and text_val.endswith("**"):
                text_val = text_val[2:-2]
                is_bold = True
            p.text = text_val
            align = PP_ALIGN.RIGHT if logical_idx == 0 else PP_ALIGN.CENTER
            apply_rtl(
                p,
                font_name=FONT_TITLE if is_bold else FONT_BODY,
                font_size=font_size,
                color=NAVY if is_bold else CHARCOAL,
                bold=is_bold,
                align=align,
                space_after=0,
                line_spacing=1.15,
            )

    return tbl_shape


def add_caption(slide, text, left, top, width):
    tb = slide.shapes.add_textbox(left, top, width, Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
    p = tf.paragraphs[0]
    p.text = text
    apply_rtl(p, font_name=FONT_BODY, font_size=11.0, color=MUTED, bold=False, align=PP_ALIGN.CENTER, space_after=0, line_spacing=1.2)
    return tb


def add_presenter_note(slide, note_paragraphs):
    notes = slide.notes_slide
    tf = notes.notes_text_frame
    tf.word_wrap = True

    if isinstance(note_paragraphs, str):
        note_paragraphs = [note_paragraphs]

    for idx, text in enumerate(note_paragraphs):
        if idx == 0 and len(tf.paragraphs) > 0:
            p = tf.paragraphs[0]
            p.text = ""
        else:
            p = tf.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        pPr.set("rtl", "1")
        p.alignment = PP_ALIGN.RIGHT
        p.space_after = Pt(8)

        parts = text.split("**")
        for p_idx, part in enumerate(parts):
            if not part:
                continue
            r = p.add_run()
            r.text = part
            is_bold = p_idx % 2 == 1
            r.font.name = "Estedad"
            r.font.size = Pt(13 if is_bold else 12)
            r.font.bold = is_bold
            r.font.color.rgb = NAVY if is_bold else CHARCOAL
            _apply_run_cs(r, "Estedad")


def convert_to_images(dpi=130):
    os.makedirs(SLIDES_IMG_DIR, exist_ok=True)
    for old_img in glob.glob(os.path.join(SLIDES_IMG_DIR, "slide-*.png")):
        try:
            os.remove(old_img)
        except Exception:
            pass
    subprocess.run(
        ["/opt/homebrew/bin/soffice", "--headless", "--convert-to", "pdf", PPTX_PATH, "--outdir", PRES_DIR],
        check=True,
    )
    subprocess.run(
        ["/opt/homebrew/bin/pdftoppm", "-png", "-r", str(dpi), PDF_PATH, os.path.join(SLIDES_IMG_DIR, "slide")],
        check=True,
    )
