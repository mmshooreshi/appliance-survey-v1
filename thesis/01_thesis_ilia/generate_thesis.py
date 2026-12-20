# -*- coding: utf-8 -*-
"""
generate_thesis.py - Master Production Generator for Amirhossein Ebadi (Ilya) Dental Thesis
Rebuilds the entire thesis based directly on the approved Zahra v54 master template.
Preserves all 10 sections, official TUMS logos, Bismillah calligraphy, legal declarations,
dot-leader tables of contents, APA 3-line tables, high-res figures, and Dual-OS font engine.
"""

import os
import re
import sys
import copy
import shutil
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

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"

NSMAP = {
    "w": W_NS,
    "r": R_NS,
    "a": A_NS,
    "wp": WP_NS,
    "pic": PIC_NS
}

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

def qname(ns, tag):
    return f"{{{ns}}}{tag}"

def create_element(name, attrs=None):
    el = etree.Element(name)
    if attrs:
        for k, v in attrs.items():
            el.attrib[k] = str(v)
    return el

def create_subelement(parent, name, attrs=None):
    el = etree.SubElement(parent, name)
    if attrs:
        for k, v in attrs.items():
            el.attrib[k] = str(v)
    return el

def make_run(text, bold=False, italic=False, font_size=28, is_english=False, is_citation=False, font_name="B Nazanin"):
    r = create_element(qname(W_NS, "r"))
    rPr = create_subelement(r, qname(W_NS, "rPr"))
    
    rFonts = create_subelement(rPr, qname(W_NS, "rFonts"))
    rFonts.attrib[qname(W_NS, "ascii")] = "Times New Roman" if (is_english or is_citation) else font_name
    rFonts.attrib[qname(W_NS, "hAnsi")] = "Times New Roman" if (is_english or is_citation) else font_name
    rFonts.attrib[qname(W_NS, "eastAsia")] = font_name
    rFonts.attrib[qname(W_NS, "cs")] = font_name
    
    if bold:
        create_subelement(rPr, qname(W_NS, "b"))
        create_subelement(rPr, qname(W_NS, "bCs"))
    if italic:
        create_subelement(rPr, qname(W_NS, "i"))
        create_subelement(rPr, qname(W_NS, "iCs"))
        
    create_subelement(rPr, qname(W_NS, "sz"), {qname(W_NS, "val"): str(font_size)})
    create_subelement(rPr, qname(W_NS, "szCs"), {qname(W_NS, "val"): str(font_size)})
    
    lang = create_subelement(rPr, qname(W_NS, "lang"))
    if is_english:
        lang.attrib[qname(W_NS, "val")] = "en-US"
    else:
        lang.attrib[qname(W_NS, "val")] = "fa-IR"
        lang.attrib[qname(W_NS, "bidi")] = "fa-IR"
        if not is_citation:
            create_subelement(rPr, qname(W_NS, "rtl"))
            
    if is_citation:
        create_subelement(rPr, qname(W_NS, "rtl"), {qname(W_NS, "val"): "0"})
        
    t = create_subelement(r, qname(W_NS, "t"))
    if text.startswith(" ") or text.endswith(" "):
        t.attrib[qname("http://www.w3.org/XML/1998/namespace", "space")] = "preserve"
    t.text = text
    return r

def make_paragraph(text="", style=None, align="right", space_before=0, space_after=140, line_spacing=276, first_indent=0, is_english=False, font_size=28, bold=False, font_name="B Nazanin"):
    p = create_element(qname(W_NS, "p"))
    pPr = create_subelement(p, qname(W_NS, "pPr"))
    
    if style:
        create_subelement(pPr, qname(W_NS, "pStyle"), {qname(W_NS, "val"): style})
        
    sp_attrs = {}
    if space_before > 0:
        sp_attrs[qname(W_NS, "before")] = str(space_before)
    if space_after > 0:
        sp_attrs[qname(W_NS, "after")] = str(space_after)
    if line_spacing > 0:
        sp_attrs[qname(W_NS, "line")] = str(line_spacing)
        sp_attrs[qname(W_NS, "lineRule")] = "auto"
    if sp_attrs:
        create_subelement(pPr, qname(W_NS, "spacing"), sp_attrs)
        
    if align:
        create_subelement(pPr, qname(W_NS, "jc"), {qname(W_NS, "val"): align})
        
    if first_indent > 0:
        create_subelement(pPr, qname(W_NS, "ind"), {qname(W_NS, "firstLine"): str(first_indent)})
        
    if not is_english:
        create_subelement(pPr, qname(W_NS, "bidi"))
        
    if text:
        if is_english:
            p.append(make_run(text, bold=bold, font_size=font_size, is_english=True))
        else:
            tokens = re.split(r'(\*\*[^*]+\*\*|\([0-9\u06F0-\u06F9\s,\u060C\-\u2013]+\))', text)
            for tok in tokens:
                if not tok:
                    continue
                if tok.startswith('**') and tok.endswith('**'):
                    inner = tok[2:-2]
                    p.append(make_run(normalize_fa(inner), bold=True, font_size=font_size, font_name=font_name))
                elif tok.startswith('(') and tok.endswith(')') and any(c in '0123456789۰۱۲۳۴۵۶۷۸۹' for c in tok):
                    p.append(make_run(to_fa(tok), bold=bold, font_size=font_size, is_citation=True, font_name=font_name))
                else:
                    p.append(make_run(normalize_fa(tok), bold=bold, font_size=font_size, font_name=font_name))
    return p

def make_heading(level, text, font_name="B Nazanin"):
    style_map = {1: "Heading1", 2: "Heading2", 3: "Heading3"}
    size_map = {1: 32, 2: 28, 3: 26}
    sp_before = {1: 400, 2: 280, 3: 200}
    sp_after = {1: 240, 2: 140, 3: 100}
    align = "center" if level == 1 else "right"
    
    p = make_paragraph(
        text=text,
        style=style_map.get(level, "Heading1"),
        align=align,
        space_before=sp_before.get(level, 280),
        space_after=sp_after.get(level, 140),
        font_size=size_map.get(level, 28),
        bold=True,
        font_name=font_name
    )
    pPr = p.find(qname(W_NS, "pPr"))
    create_subelement(pPr, qname(W_NS, "keepNext"))
    return p

def make_toc_item(text, page_str, level=1, font_name="B Nazanin"):
    p = create_element(qname(W_NS, "p"))
    pPr = create_subelement(p, qname(W_NS, "pPr"))
    style_val = f"TOC{level}"
    create_subelement(pPr, qname(W_NS, "pStyle"), {qname(W_NS, "val"): style_val})
    create_subelement(pPr, qname(W_NS, "spacing"), {qname(W_NS, "after"): "80"})
    create_subelement(pPr, qname(W_NS, "jc"), {qname(W_NS, "val"): "right"})
    
    tabs = create_subelement(pPr, qname(W_NS, "tabs"))
    create_subelement(tabs, qname(W_NS, "tab"), {
        qname(W_NS, "val"): "right",
        qname(W_NS, "leader"): "dot",
        qname(W_NS, "pos"): "8778"
    })
    
    if level == 2:
        create_subelement(pPr, qname(W_NS, "ind"), {qname(W_NS, "right"): "280"})
    elif level == 3:
        create_subelement(pPr, qname(W_NS, "ind"), {qname(W_NS, "right"): "560"})
        
    create_subelement(pPr, qname(W_NS, "bidi"))
    
    is_bold = (level == 1)
    r1 = make_run(normalize_fa(text), bold=is_bold, font_size=24, font_name=font_name)
    p.append(r1)
    
    r_tab = create_element(qname(W_NS, "r"))
    rPr_tab = create_subelement(r_tab, qname(W_NS, "rPr"))
    create_subelement(rPr_tab, qname(W_NS, "rtl"))
    create_subelement(r_tab, qname(W_NS, "tab"))
    p.append(r_tab)
    
    r_pg = make_run(to_fa(page_str), bold=is_bold, font_size=24, font_name=font_name)
    p.append(r_pg)
    return p

def make_drawing_p(rId, cx, cy, title="Picture"):
    p = create_element(qname(W_NS, "p"))
    pPr = create_subelement(p, qname(W_NS, "pPr"))
    create_subelement(pPr, qname(W_NS, "spacing"), {qname(W_NS, "before"): "160", qname(W_NS, "after"): "80"})
    create_subelement(pPr, qname(W_NS, "jc"), {qname(W_NS, "val"): "center"})
    create_subelement(pPr, qname(W_NS, "bidi"))
    
    r = create_subelement(p, qname(W_NS, "r"))
    rPr = create_subelement(r, qname(W_NS, "rPr"))
    create_subelement(rPr, qname(W_NS, "noProof"))
    create_subelement(rPr, qname(W_NS, "rtl"))
    
    drawing = create_subelement(r, qname(W_NS, "drawing"))
    inline = create_subelement(drawing, qname(WP_NS, "inline"), {
        "distT": "0", "distB": "0", "distL": "0", "distR": "0"
    })
    create_subelement(inline, qname(WP_NS, "extent"), {"cx": str(cx), "cy": str(cy)})
    create_subelement(inline, qname(WP_NS, "effectExtent"), {"l": "0", "t": "0", "r": "0", "b": "0"})
    create_subelement(inline, qname(WP_NS, "docPr"), {"id": "100", "name": title})
    
    cNvGraphicFramePr = create_subelement(inline, qname(WP_NS, "cNvGraphicFramePr"))
    create_subelement(cNvGraphicFramePr, qname(A_NS, "graphicFrameLocks"), {"noChangeAspect": "1"})
    
    graphic = create_subelement(inline, qname(A_NS, "graphic"))
    graphicData = create_subelement(graphic, qname(A_NS, "graphicData"), {
        "uri": "http://schemas.openxmlformats.org/drawingml/2006/picture"
    })
    
    pic = create_subelement(graphicData, qname(PIC_NS, "pic"))
    nvPicPr = create_subelement(pic, qname(PIC_NS, "nvPicPr"))
    create_subelement(nvPicPr, qname(PIC_NS, "cNvPr"), {"id": "0", "name": f"{title}.png"})
    create_subelement(nvPicPr, qname(PIC_NS, "cNvPicPr"))
    
    blipFill = create_subelement(pic, qname(PIC_NS, "blipFill"))
    create_subelement(blipFill, qname(A_NS, "blip"), {qname(R_NS, "embed"): rId})
    stretch = create_subelement(blipFill, qname(A_NS, "stretch"))
    create_subelement(stretch, qname(A_NS, "fillRect"))
    
    spPr = create_subelement(pic, qname(PIC_NS, "spPr"))
    xfrm = create_subelement(spPr, qname(A_NS, "xfrm"))
    create_subelement(xfrm, qname(A_NS, "off"), {"x": "0", "y": "0"})
    create_subelement(xfrm, qname(A_NS, "ext"), {"cx": str(cx), "cy": str(cy)})
    prstGeom = create_subelement(spPr, qname(A_NS, "prstGeom"), {"prst": "rect"})
    create_subelement(prstGeom, qname(A_NS, "avLst"))
    
    return p

def make_apa_table(rows_data, col_widths=None, font_name="B Nazanin"):
    tbl = create_element(qname(W_NS, "tbl"))
    tblPr = create_subelement(tbl, qname(W_NS, "tblPr"))
    create_subelement(tblPr, qname(W_NS, "bidiVisual"))
    create_subelement(tblPr, qname(W_NS, "tblW"), {qname(W_NS, "w"): "9224", qname(W_NS, "type"): "dxa"})
    create_subelement(tblPr, qname(W_NS, "jc"), {qname(W_NS, "val"): "center"})
    
    borders = create_subelement(tblPr, qname(W_NS, "tblBorders"))
    create_subelement(borders, qname(W_NS, "top"), {qname(W_NS, "val"): "single", qname(W_NS, "sz"): "12", qname(W_NS, "space"): "0", qname(W_NS, "color"): "000000"})
    create_subelement(borders, qname(W_NS, "bottom"), {qname(W_NS, "val"): "single", qname(W_NS, "sz"): "12", qname(W_NS, "space"): "0", qname(W_NS, "color"): "000000"})
    create_subelement(borders, qname(W_NS, "insideH"), {qname(W_NS, "val"): "single", qname(W_NS, "sz"): "4", qname(W_NS, "space"): "0", qname(W_NS, "color"): "D0D3D4"})
    create_subelement(borders, qname(W_NS, "left"), {qname(W_NS, "val"): "none"})
    create_subelement(borders, qname(W_NS, "right"), {qname(W_NS, "val"): "none"})
    create_subelement(borders, qname(W_NS, "insideV"), {qname(W_NS, "val"): "none"})
    
    tblCellMar = create_subelement(tblPr, qname(W_NS, "tblCellMar"))
    create_subelement(tblCellMar, qname(W_NS, "top"), {qname(W_NS, "w"): "80", qname(W_NS, "type"): "dxa"})
    create_subelement(tblCellMar, qname(W_NS, "bottom"), {qname(W_NS, "w"): "80", qname(W_NS, "type"): "dxa"})
    create_subelement(tblCellMar, qname(W_NS, "left"), {qname(W_NS, "w"): "100", qname(W_NS, "type"): "dxa"})
    create_subelement(tblCellMar, qname(W_NS, "right"), {qname(W_NS, "w"): "100", qname(W_NS, "type"): "dxa"})

    num_cols = max(len(r) for r in rows_data) if rows_data else 1
    if not col_widths or len(col_widths) != num_cols:
        col_w = int(9224 / num_cols)
        col_widths = [col_w] * num_cols

    tblGrid = create_subelement(tbl, qname(W_NS, "tblGrid"))
    for w in col_widths:
        create_subelement(tblGrid, qname(W_NS, "gridCol"), {qname(W_NS, "w"): str(w)})

    for r_idx, row_items in enumerate(rows_data):
        tr = create_subelement(tbl, qname(W_NS, "tr"))
        trPr = create_subelement(tr, qname(W_NS, "trPr"))
        create_subelement(trPr, qname(W_NS, "cantSplit"))
        if r_idx == 0:
            create_subelement(trPr, qname(W_NS, "tblHeader"))
            
        for c_idx, cell_text in enumerate(row_items):
            tc = create_subelement(tr, qname(W_NS, "tc"))
            tcPr = create_subelement(tc, qname(W_NS, "tcPr"))
            cw = col_widths[c_idx] if c_idx < len(col_widths) else col_widths[-1]
            create_subelement(tcPr, qname(W_NS, "tcW"), {qname(W_NS, "w"): str(cw), qname(W_NS, "type"): "dxa"})
            create_subelement(tcPr, qname(W_NS, "vAlign"), {qname(W_NS, "val"): "center"})
            
            if r_idx == 0:
                create_subelement(tcPr, qname(W_NS, "shd"), {qname(W_NS, "val"): "clear", qname(W_NS, "color"): "auto", qname(W_NS, "fill"): "EAEAEA"})
                tcBorders = create_subelement(tcPr, qname(W_NS, "tcBorders"))
                create_subelement(tcBorders, qname(W_NS, "bottom"), {qname(W_NS, "val"): "single", qname(W_NS, "sz"): "8", qname(W_NS, "space"): "0", qname(W_NS, "color"): "000000"})
                
            p = create_subelement(tc, qname(W_NS, "p"))
            pPr = create_subelement(p, qname(W_NS, "pPr"))
            align_val = "center" if (r_idx == 0 or c_idx > 0) else "right"
            create_subelement(pPr, qname(W_NS, "jc"), {qname(W_NS, "val"): align_val})
            create_subelement(pPr, qname(W_NS, "spacing"), {qname(W_NS, "after"): "0", qname(W_NS, "line"): "240", qname(W_NS, "lineRule"): "auto"})
            create_subelement(pPr, qname(W_NS, "bidi"))
            
            p.append(make_run(normalize_fa(cell_text), bold=(r_idx == 0), font_size=22, font_name=font_name))
            
    return tbl

def make_page_break():
    p = create_element(qname(W_NS, "p"))
    r = create_subelement(p, qname(W_NS, "r"))
    create_subelement(r, qname(W_NS, "br"), {qname(W_NS, "type"): "page"})
    return p

def make_divider_page(ch_num_text, ch_title_text, font_name="B Nazanin"):
    p1 = create_element(qname(W_NS, "p"))
    pPr1 = create_subelement(p1, qname(W_NS, "pPr"))
    create_subelement(pPr1, qname(W_NS, "spacing"), {qname(W_NS, "before"): "1200"})
    create_subelement(pPr1, qname(W_NS, "jc"), {qname(W_NS, "val"): "center"})
    create_subelement(pPr1, qname(W_NS, "bidi"))
    p1.append(make_run(ch_num_text, bold=True, font_size=32, font_name=font_name))
    
    p2 = create_element(qname(W_NS, "p"))
    pPr2 = create_subelement(p2, qname(W_NS, "pPr"))
    create_subelement(pPr2, qname(W_NS, "spacing"), {qname(W_NS, "before"): "280"})
    create_subelement(pPr2, qname(W_NS, "jc"), {qname(W_NS, "val"): "center"})
    create_subelement(pPr2, qname(W_NS, "bidi"))
    p2.append(make_run(ch_title_text, bold=True, font_size=32, font_name=font_name))
    return p1, p2

def parse_md_file(filepath):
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
            blocks.append(("h3", line[4:].strip()))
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

print("Generator core functions defined.")
