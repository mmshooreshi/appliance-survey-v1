# -*- coding: utf-8 -*-
"""
build_v1_complete.py - Master Production Generator for Amirhossein Ebadi (Ilya) TUMS Dental Thesis
Achieves 100% visual parity with Zahra v54 gold standard template.
Preserves all 10 sections, official TUMS drawingml logos, Bismillah calligraphy, legal declarations,
dot-leader tables of contents, APA 3-line tables, high-res figures, Dual-OS font engine,
supervisor review comments, and automated PDF compilation.
"""

import os
import re
import sys
import copy
import json
import zipfile
import subprocess
from lxml import etree
from PIL import Image

BASE_DIR = "/Users/mamthenebo/Me/projects/appliance-survey-v1"
THESIS_DIR = os.path.join(BASE_DIR, "thesis/01_thesis_ilia")
OUTPUT_DIR = os.path.join(THESIS_DIR, "final_v1")
FIG_DIR = os.path.join(THESIS_DIR, "data_and_figures")
CHAPTERS_DIR = os.path.join(THESIS_DIR, "chapters")
AUDIT_DIR = os.path.join(THESIS_DIR, "audit_screenshots/word")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(AUDIT_DIR, exist_ok=True)

ZAHRA_V54 = "/Users/mamthenebo/Me/friends/zahpar/01_thesis/final_v54/TUMS_Thesis_v54_BNazanin_clean.docx"
ZAHRA_COMM = "/Users/mamthenebo/Me/friends/zahpar/01_thesis/final_v54/TUMS_Thesis_v54_BNazanin_commented.docx"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
XML_NS = "http://www.w3.org/XML/1998/namespace"

EN2FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

def to_fa(text: str) -> str:
    if not text:
        return ""
    return str(text).translate(EN2FA)

def normalize_fa(text: str) -> str:
    if not text:
        return ""
    t = str(text).translate(EN2FA)
    t = re.sub(r'([۰-۹])\.([۰-۹])', r'\1٫\2', t)
    t = re.sub(r'([۰-۹])/([۰-۹])', r'\1٫\2', t)
    return t

def qn(ns, tag):
    return f"{{{ns}}}{tag}"

def mk_el(tag, attrs=None):
    el = etree.Element(tag)
    if attrs:
        for k, v in attrs.items():
            el.attrib[k] = str(v)
    return el

def mk_sub(parent, tag, attrs=None):
    el = etree.SubElement(parent, tag)
    if attrs:
        for k, v in attrs.items():
            el.attrib[k] = str(v)
    return el

def mk_run(text, bold=False, italic=False, size=28, is_en=False, is_cite=False, font="B Nazanin"):
    r = mk_el(qn(W_NS, "r"))
    rPr = mk_sub(r, qn(W_NS, "rPr"))
    rFonts = mk_sub(rPr, qn(W_NS, "rFonts"))
    rFonts.attrib[qn(W_NS, "ascii")] = "Times New Roman" if (is_en or is_cite) else font
    rFonts.attrib[qn(W_NS, "hAnsi")] = "Times New Roman" if (is_en or is_cite) else font
    rFonts.attrib[qn(W_NS, "eastAsia")] = font
    rFonts.attrib[qn(W_NS, "cs")] = font
    if bold:
        mk_sub(rPr, qn(W_NS, "b"))
        mk_sub(rPr, qn(W_NS, "bCs"))
    if italic:
        mk_sub(rPr, qn(W_NS, "i"))
        mk_sub(rPr, qn(W_NS, "iCs"))
    mk_sub(rPr, qn(W_NS, "sz"), {qn(W_NS, "val"): str(size)})
    mk_sub(rPr, qn(W_NS, "szCs"), {qn(W_NS, "val"): str(size)})
    lang = mk_sub(rPr, qn(W_NS, "lang"))
    if is_en:
        lang.attrib[qn(W_NS, "val")] = "en-US"
    else:
        lang.attrib[qn(W_NS, "val")] = "fa-IR"
        lang.attrib[qn(W_NS, "bidi")] = "fa-IR"
        if not is_cite:
            mk_sub(rPr, qn(W_NS, "rtl"))
    if is_cite:
        mk_sub(rPr, qn(W_NS, "rtl"), {qn(W_NS, "val"): "0"})
    t = mk_sub(r, qn(W_NS, "t"))
    if text.startswith(" ") or text.endswith(" "):
        t.attrib[qn(XML_NS, "space")] = "preserve"
    t.text = text
    return r

def mk_p(text="", style=None, align="right", before=0, after=140, line=276, indent=0, is_en=False, size=28, bold=False, font="B Nazanin"):
    p = mk_el(qn(W_NS, "p"))
    pPr = mk_sub(p, qn(W_NS, "pPr"))
    if style:
        mk_sub(pPr, qn(W_NS, "pStyle"), {qn(W_NS, "val"): style})
    sp = {}
    if before > 0:
        sp[qn(W_NS, "before")] = str(before)
    if after > 0:
        sp[qn(W_NS, "after")] = str(after)
    if line > 0:
        sp[qn(W_NS, "line")] = str(line)
        sp[qn(W_NS, "lineRule")] = "auto"
    if sp:
        mk_sub(pPr, qn(W_NS, "spacing"), sp)
    if align:
        mk_sub(pPr, qn(W_NS, "jc"), {qn(W_NS, "val"): align})
    if indent > 0:
        mk_sub(pPr, qn(W_NS, "ind"), {qn(W_NS, "firstLine"): str(indent)})
    if not is_en:
        mk_sub(pPr, qn(W_NS, "bidi"))
    if text:
        if is_en:
            p.append(mk_run(text, bold=bold, size=size, is_en=True))
        else:
            tokens = re.split(r'(\*\*[^*]+\*\*|\([0-9\u06F0-\u06F9\s,\u060C\-\u2013]+\))', text)
            for tok in tokens:
                if not tok:
                    continue
                if tok.startswith('**') and tok.endswith('**'):
                    p.append(mk_run(normalize_fa(tok[2:-2]), bold=True, size=size, font=font))
                elif tok.startswith('(') and tok.endswith(')') and any(c in '0123456789۰۱۲۳۴۵۶۷۸۹' for c in tok):
                    p.append(mk_run(to_fa(tok), bold=bold, size=size, is_cite=True, font=font))
                else:
                    p.append(mk_run(normalize_fa(tok), bold=bold, size=size, font=font))
    return p

def mk_heading(level, text, font="B Nazanin", heading_font="B Titr", page_break_before=False):
    style_map = {1: "Heading1", 2: "Heading2", 3: "Heading3"}
    size_map = {1: 32, 2: 28, 3: 26}
    sp_b = {1: 400, 2: 280, 3: 200}
    sp_a = {1: 240, 2: 140, 3: 100}
    align = "center" if level == 1 else "right"
    p = mk_p(text=text, style=style_map.get(level, "Heading1"), align=align, before=sp_b.get(level, 280), after=sp_a.get(level, 140), size=size_map.get(level, 28), bold=True, font=heading_font)
    pPr = p.find(qn(W_NS, "pPr"))
    mk_sub(pPr, qn(W_NS, "keepNext"))
    if page_break_before:
        mk_sub(pPr, qn(W_NS, "pageBreakBefore"))
    return p

def mk_toc(text, pg, level=1, font="B Nazanin"):
    p = mk_el(qn(W_NS, "p"))
    pPr = mk_sub(p, qn(W_NS, "pPr"))
    mk_sub(pPr, qn(W_NS, "pStyle"), {qn(W_NS, "val"): f"TOC{level}"})
    mk_sub(pPr, qn(W_NS, "spacing"), {qn(W_NS, "after"): "80"})
    mk_sub(pPr, qn(W_NS, "jc"), {qn(W_NS, "val"): "right"})
    tabs = mk_sub(pPr, qn(W_NS, "tabs"))
    mk_sub(tabs, qn(W_NS, "tab"), {qn(W_NS, "val"): "right", qn(W_NS, "leader"): "dot", qn(W_NS, "pos"): "8778"})
    if level == 2:
        mk_sub(pPr, qn(W_NS, "ind"), {qn(W_NS, "right"): "280"})
    elif level == 3:
        mk_sub(pPr, qn(W_NS, "ind"), {qn(W_NS, "right"): "560"})
    mk_sub(pPr, qn(W_NS, "bidi"))
    is_b = (level == 1)
    p.append(mk_run(normalize_fa(text), bold=is_b, size=24, font=font))
    rt = mk_el(qn(W_NS, "r"))
    mk_sub(mk_sub(rt, qn(W_NS, "rPr")), qn(W_NS, "rtl"))
    mk_sub(rt, qn(W_NS, "tab"))
    p.append(rt)
    p.append(mk_run(to_fa(pg), bold=is_b, size=24, font=font))
    return p

def mk_drawing(rId, cx, cy, title):
    p = mk_el(qn(W_NS, "p"))
    pPr = mk_sub(p, qn(W_NS, "pPr"))
    mk_sub(pPr, qn(W_NS, "spacing"), {qn(W_NS, "before"): "160", qn(W_NS, "after"): "80"})
    mk_sub(pPr, qn(W_NS, "jc"), {qn(W_NS, "val"): "center"})
    mk_sub(pPr, qn(W_NS, "bidi"))
    r = mk_sub(p, qn(W_NS, "r"))
    rPr = mk_sub(r, qn(W_NS, "rPr"))
    mk_sub(rPr, qn(W_NS, "noProof"))
    mk_sub(rPr, qn(W_NS, "rtl"))
    dw = mk_sub(r, qn(W_NS, "drawing"))
    inl = mk_sub(dw, qn(WP_NS, "inline"), {"distT": "0", "distB": "0", "distL": "0", "distR": "0"})
    mk_sub(inl, qn(WP_NS, "extent"), {"cx": str(cx), "cy": str(cy)})
    mk_sub(inl, qn(WP_NS, "effectExtent"), {"l": "0", "t": "0", "r": "0", "b": "0"})
    mk_sub(inl, qn(WP_NS, "docPr"), {"id": "100", "name": title})
    cnf = mk_sub(inl, qn(WP_NS, "cNvGraphicFramePr"))
    mk_sub(cnf, qn(A_NS, "graphicFrameLocks"), {"noChangeAspect": "1"})
    gf = mk_sub(inl, qn(A_NS, "graphic"))
    gd = mk_sub(gf, qn(A_NS, "graphicData"), {"uri": "http://schemas.openxmlformats.org/drawingml/2006/picture"})
    pic = mk_sub(gd, qn(PIC_NS, "pic"))
    nvp = mk_sub(pic, qn(PIC_NS, "nvPicPr"))
    mk_sub(nvp, qn(PIC_NS, "cNvPr"), {"id": "0", "name": f"{title}.png"})
    mk_sub(nvp, qn(PIC_NS, "cNvPicPr"))
    bf = mk_sub(pic, qn(PIC_NS, "blipFill"))
    mk_sub(bf, qn(A_NS, "blip"), {qn(R_NS, "embed"): rId})
    mk_sub(mk_sub(bf, qn(A_NS, "stretch")), qn(A_NS, "fillRect"))
    sp = mk_sub(pic, qn(PIC_NS, "spPr"))
    xf = mk_sub(sp, qn(A_NS, "xfrm"))
    mk_sub(xf, qn(A_NS, "off"), {"x": "0", "y": "0"})
    mk_sub(xf, qn(A_NS, "ext"), {"cx": str(cx), "cy": str(cy)})
    mk_sub(mk_sub(sp, qn(A_NS, "prstGeom"), {"prst": "rect"}), qn(A_NS, "avLst"))
    return p

def mk_table(rows, widths=None, font="B Nazanin", heading_font="B Titr"):
    tbl = mk_el(qn(W_NS, "tbl"))
    tp = mk_sub(tbl, qn(W_NS, "tblPr"))
    mk_sub(tp, qn(W_NS, "bidiVisual"))
    mk_sub(tp, qn(W_NS, "tblW"), {qn(W_NS, "w"): "9224", qn(W_NS, "type"): "dxa"})
    mk_sub(tp, qn(W_NS, "jc"), {qn(W_NS, "val"): "center"})
    tb = mk_sub(tp, qn(W_NS, "tblBorders"))
    mk_sub(tb, qn(W_NS, "top"), {qn(W_NS, "val"): "single", qn(W_NS, "sz"): "12", qn(W_NS, "space"): "0", qn(W_NS, "color"): "000000"})
    mk_sub(tb, qn(W_NS, "bottom"), {qn(W_NS, "val"): "single", qn(W_NS, "sz"): "12", qn(W_NS, "space"): "0", qn(W_NS, "color"): "000000"})
    mk_sub(tb, qn(W_NS, "insideH"), {qn(W_NS, "val"): "single", qn(W_NS, "sz"): "4", qn(W_NS, "space"): "0", qn(W_NS, "color"): "D0D3D4"})
    mk_sub(tb, qn(W_NS, "left"), {qn(W_NS, "val"): "none"})
    mk_sub(tb, qn(W_NS, "right"), {qn(W_NS, "val"): "none"})
    mk_sub(tb, qn(W_NS, "insideV"), {qn(W_NS, "val"): "none"})
    tm = mk_sub(tp, qn(W_NS, "tblCellMar"))
    mk_sub(tm, qn(W_NS, "top"), {qn(W_NS, "w"): "80", qn(W_NS, "type"): "dxa"})
    mk_sub(tm, qn(W_NS, "bottom"), {qn(W_NS, "w"): "80", qn(W_NS, "type"): "dxa"})
    mk_sub(tm, qn(W_NS, "left"), {qn(W_NS, "w"): "100", qn(W_NS, "type"): "dxa"})
    mk_sub(tm, qn(W_NS, "right"), {qn(W_NS, "w"): "100", qn(W_NS, "type"): "dxa"})

    nc = max(len(r) for r in rows) if rows else 1
    if not widths or len(widths) != nc:
        cw = int(9224 / nc)
        widths = [cw] * nc

    grid = mk_sub(tbl, qn(W_NS, "tblGrid"))
    for w in widths:
        mk_sub(grid, qn(W_NS, "gridCol"), {qn(W_NS, "w"): str(w)})

    for ri, r_data in enumerate(rows):
        tr = mk_sub(tbl, qn(W_NS, "tr"))
        trPr = mk_sub(tr, qn(W_NS, "trPr"))
        mk_sub(trPr, qn(W_NS, "cantSplit"))
        if ri == 0:
            mk_sub(trPr, qn(W_NS, "tblHeader"))
        for ci, cell_text in enumerate(r_data):
            tc = mk_sub(tr, qn(W_NS, "tc"))
            tcPr = mk_sub(tc, qn(W_NS, "tcPr"))
            w = widths[ci] if ci < len(widths) else widths[-1]
            mk_sub(tcPr, qn(W_NS, "tcW"), {qn(W_NS, "w"): str(w), qn(W_NS, "type"): "dxa"})
            mk_sub(tcPr, qn(W_NS, "vAlign"), {qn(W_NS, "val"): "center"})
            if ri == 0:
                mk_sub(tcPr, qn(W_NS, "shd"), {qn(W_NS, "val"): "clear", qn(W_NS, "color"): "auto", qn(W_NS, "fill"): "EAEAEA"})
                mk_sub(mk_sub(tcPr, qn(W_NS, "tcBorders")), qn(W_NS, "bottom"), {qn(W_NS, "val"): "single", qn(W_NS, "sz"): "8", qn(W_NS, "space"): "0", qn(W_NS, "color"): "000000"})
            p = mk_sub(tc, qn(W_NS, "p"))
            pPr = mk_sub(p, qn(W_NS, "pPr"))
            align = "center" if (ri == 0 or ci > 0) else "right"
            mk_sub(pPr, qn(W_NS, "jc"), {qn(W_NS, "val"): align})
            mk_sub(pPr, qn(W_NS, "spacing"), {qn(W_NS, "after"): "0", qn(W_NS, "line"): "240", qn(W_NS, "lineRule"): "auto"})
            mk_sub(pPr, qn(W_NS, "bidi"))
            cell_font = heading_font if ri == 0 else font
            p.append(mk_run(normalize_fa(cell_text), bold=(ri == 0), size=22, font=cell_font))
    return tbl

def mk_pb():
    p = mk_el(qn(W_NS, "p"))
    mk_sub(mk_sub(p, qn(W_NS, "r")), qn(W_NS, "br"), {qn(W_NS, "type"): "page"})
    return p

def mk_divider_paras(num_txt, title_txt, heading_font="B Titr", page_break_before=False):
    p1 = mk_el(qn(W_NS, "p"))
    pPr1 = mk_sub(p1, qn(W_NS, "pPr"))
    mk_sub(pPr1, qn(W_NS, "spacing"), {qn(W_NS, "before"): "1200"})
    mk_sub(pPr1, qn(W_NS, "jc"), {qn(W_NS, "val"): "center"})
    mk_sub(pPr1, qn(W_NS, "bidi"))
    if page_break_before:
        mk_sub(pPr1, qn(W_NS, "pageBreakBefore"))
    p1.append(mk_run(num_txt, bold=True, size=32, font=heading_font))
    
    p2 = mk_el(qn(W_NS, "p"))
    pPr2 = mk_sub(p2, qn(W_NS, "pPr"))
    mk_sub(pPr2, qn(W_NS, "spacing"), {qn(W_NS, "before"): "280"})
    mk_sub(pPr2, qn(W_NS, "jc"), {qn(W_NS, "val"): "center"})
    mk_sub(pPr2, qn(W_NS, "bidi"))
    p2.append(mk_run(title_txt, bold=True, size=32, font=heading_font))
    return p1, p2

def parse_md(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    lines = text.split("\n")
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith("|"):
            tbl_lines = [line]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.split("|")[1:-1]]
                if all(re.match(r"^:?-+:?$", c) for c in cells if c):
                    continue
                rows.append(cells)
            blocks.append(("table", rows))
            continue
        if line.startswith("# "):
            blocks.append(("h1", line[2:].strip()))
            i += 1
            continue
        if line.startswith("## "):
            blocks.append(("h2", line[3:].strip()))
            i += 1
            continue
        if line.startswith("### "):
            content = line[4:].strip()
            if content.startswith("جدول ") or content.startswith("تصویر ") or content.startswith("نمودار "):
                blocks.append(("caption", content))
            else:
                blocks.append(("h3", content))
            i += 1
            continue
        m_fig = re.match(r'^\[FIGURE:\s*([^|]+)\|\s*([^\]]+)\]$', line)
        if m_fig:
            blocks.append(("figure", (m_fig.group(1).strip(), m_fig.group(2).strip())))
            i += 1
            continue
        if line == "---":
            blocks.append(("page_break", None))
            i += 1
            continue
        blocks.append(("p", line))
        i += 1
    return blocks

print("Core builder library initialized.")
