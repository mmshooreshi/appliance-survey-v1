# -*- coding: utf-8 -*-
"""
build_full.py - Production Thesis Compiler for Amirhossein Ebadi (Ilya)
"""
import os, sys, re, copy, json, zipfile, subprocess
from lxml import etree
from PIL import Image

BASE = "/Users/mamthenebo/Me/projects/appliance-survey-v1/thesis/01_thesis_ilia"
ZAHRA = "/Users/mamthenebo/Me/friends/zahpar/01_thesis/final_v54/TUMS_Thesis_v54_BNazanin_clean.docx"
ZAHRA_COMM = "/Users/mamthenebo/Me/friends/zahpar/01_thesis/final_v54/TUMS_Thesis_v54_BNazanin_commented.docx"
FINAL_DIR = os.path.join(BASE, "final_v1")
FIG_DIR = os.path.join(BASE, "data_and_figures")
CHAP_DIR = os.path.join(BASE, "chapters")
AUDIT_DIR = os.path.join(BASE, "audit_screenshots/word")
os.makedirs(FINAL_DIR, exist_ok=True)
os.makedirs(AUDIT_DIR, exist_ok=True)

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
XML_NS = "http://www.w3.org/XML/1998/namespace"

EN2FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
def to_fa(t): return str(t).translate(EN2FA) if t else ""
def norm_fa(t):
    if not t: return ""
    s = str(t).translate(EN2FA)
    s = re.sub(r'([۰-۹])\.([۰-۹])', r'\1٫\2', s)
    s = re.sub(r'([۰-۹])/([۰-۹])', r'\1٫\2', s)
    return s

def qn(ns, tag): return f"{{{ns}}}{tag}"
def mk_el(tag, attrs=None):
    el = etree.Element(tag)
    if attrs:
        for k, v in attrs.items(): el.attrib[k] = str(v)
    return el
def mk_sub(p, tag, attrs=None):
    el = etree.SubElement(p, tag)
    if attrs:
        for k, v in attrs.items(): el.attrib[k] = str(v)
    return el

def mk_run(text, bold=False, italic=False, size=28, is_en=False, is_cite=False, font="B Nazanin"):
    r = mk_el(qn(W_NS, "r"))
    rPr = mk_sub(r, qn(W_NS, "rPr"))
    rFonts = mk_sub(rPr, qn(W_NS, "rFonts"))
    rFonts.attrib[qn(W_NS, "ascii")] = "Times New Roman" if (is_en or is_cite) else font
    rFonts.attrib[qn(W_NS, "hAnsi")] = "Times New Roman" if (is_en or is_cite) else font
    rFonts.attrib[qn(W_NS, "eastAsia")] = "Times New Roman" if is_en else font
    rFonts.attrib[qn(W_NS, "cs")] = "Times New Roman" if is_en else font
    rFonts.attrib[qn(W_NS, "hint")] = "default" if is_en else "cs"
    if bold:
        mk_sub(rPr, qn(W_NS, "b"))
        mk_sub(rPr, qn(W_NS, "bCs"))
    if italic:
        mk_sub(rPr, qn(W_NS, "i"))
        mk_sub(rPr, qn(W_NS, "iCs"))
    mk_sub(rPr, qn(W_NS, "sz"), {qn(W_NS, "val"): str(size)})
    mk_sub(rPr, qn(W_NS, "szCs"), {qn(W_NS, "val"): str(size)})
    if not is_en and not is_cite:
        mk_sub(rPr, qn(W_NS, "rtl"))
    else:
        mk_sub(rPr, qn(W_NS, "rtl"), {qn(W_NS, "val"): "0"})
    lang = mk_sub(rPr, qn(W_NS, "lang"))
    if is_en:
        lang.attrib[qn(W_NS, "val")] = "en-US"
        lang.attrib[qn(W_NS, "bidi")] = "en-US"
    else:
        lang.attrib[qn(W_NS, "val")] = "fa-IR"
        lang.attrib[qn(W_NS, "bidi")] = "fa-IR"
    lines = text.split("\n")
    for i, line_txt in enumerate(lines):
        if i > 0:
            mk_sub(r, qn(W_NS, "br"))
        if line_txt:
            t = mk_sub(r, qn(W_NS, "t"))
            if line_txt.startswith(" ") or line_txt.endswith(" "):
                t.attrib[qn(XML_NS, "space")] = "preserve"
            t.text = line_txt
    return r

def mk_p(text="", style=None, align="both", before=0, after=140, line=300, indent=0, hanging=0, is_en=False, size=28, bold=False, font="B Nazanin", keep_next=False, page_break_before=False):
    p = mk_el(qn(W_NS, "p"))
    pPr = mk_sub(p, qn(W_NS, "pPr"))
    if style: mk_sub(pPr, qn(W_NS, "pStyle"), {qn(W_NS, "val"): style})
    if keep_next: mk_sub(pPr, qn(W_NS, "keepNext"))
    if page_break_before: mk_sub(pPr, qn(W_NS, "pageBreakBefore"))
    if is_en:
        mk_sub(pPr, qn(W_NS, "bidi"), {qn(W_NS, "val"): "0"})
    else:
        mk_sub(pPr, qn(W_NS, "bidi"))
    sp = {}
    if before > 0: sp[qn(W_NS, "before")] = str(before)
    if after > 0: sp[qn(W_NS, "after")] = str(after)
    if line > 0:
        sp[qn(W_NS, "line")] = str(line)
        sp[qn(W_NS, "lineRule")] = "auto"
    if sp: mk_sub(pPr, qn(W_NS, "spacing"), sp)
    if indent > 0: mk_sub(pPr, qn(W_NS, "ind"), {qn(W_NS, "firstLine"): str(indent)})
    elif hanging > 0: mk_sub(pPr, qn(W_NS, "ind"), {qn(W_NS, "left"): str(hanging), qn(W_NS, "hanging"): str(hanging)})
    if align: mk_sub(pPr, qn(W_NS, "jc"), {qn(W_NS, "val"): align})
    pr_rPr = mk_sub(pPr, qn(W_NS, "rPr"))
    if is_en:
        mk_sub(pr_rPr, qn(W_NS, "rFonts"), {qn(W_NS, "ascii"): "Times New Roman", qn(W_NS, "eastAsia"): "Times New Roman", qn(W_NS, "hAnsi"): "Times New Roman", qn(W_NS, "cs"): "Times New Roman"})
        mk_sub(pr_rPr, qn(W_NS, "sz"), {qn(W_NS, "val"): str(size)})
        mk_sub(pr_rPr, qn(W_NS, "szCs"), {qn(W_NS, "val"): str(size)})
        mk_sub(pr_rPr, qn(W_NS, "lang"), {qn(W_NS, "val"): "en-US", qn(W_NS, "bidi"): "en-US"})
    else:
        mk_sub(pr_rPr, qn(W_NS, "lang"), {qn(W_NS, "val"): "fa-IR", qn(W_NS, "bidi"): "fa-IR"})
    if text:
        if is_en:
            tokens = re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text)
            for tok in tokens:
                if not tok: continue
                if tok.startswith('**') and tok.endswith('**') and len(tok) >= 4:
                    p.append(mk_run(tok[2:-2], bold=True, size=size, is_en=True, font="Times New Roman"))
                elif tok.startswith('*') and tok.endswith('*') and len(tok) >= 2:
                    p.append(mk_run(tok[1:-1], italic=True, size=size, is_en=True, font="Times New Roman"))
                else:
                    p.append(mk_run(tok, bold=bold, size=size, is_en=True, font="Times New Roman"))
        else:
            tokens = re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*|\([0-9۰-۹\s,،\-–]+\))', text)
            for tok in tokens:
                if not tok: continue
                if tok.startswith('**') and tok.endswith('**') and len(tok) >= 4:
                    p.append(mk_run(norm_fa(tok[2:-2]), bold=True, size=size, font=font))
                elif tok.startswith('*') and tok.endswith('*') and len(tok) >= 2:
                    p.append(mk_run(norm_fa(tok[1:-1]), italic=True, size=size, font=font))
                elif tok.startswith('(') and tok.endswith(')') and any(c in '0123456789۰۱۲۳۴۵۶۷۸۹' for c in tok):
                    p.append(mk_run(to_fa(tok), bold=bold, size=size, is_cite=True, font=font))
                else:
                    p.append(mk_run(norm_fa(tok), bold=bold, size=size, font=font))
    return p

def mk_heading(level, text, font="B Nazanin", heading_font="B Titr", page_break_before=False, is_en=False, before=None, after=None):
    style_map = {1: "Heading1", 2: "Heading2", 3: "Heading3"}
    size_map = {1: 32, 2: 28, 3: 26}
    sp_b = {1: 400, 2: 280, 3: 200}
    sp_a = {1: 240, 2: 140, 3: 100}
    # In OpenXML bidi mode, 'left' aligns to the physical right margin (trailing edge of reading frame)
    align = "center" if level == 1 else "left"
    b_val = before if before is not None else sp_b.get(level, 280)
    a_val = after if after is not None else sp_a.get(level, 140)
    return mk_p(text=text, style=style_map.get(level, "Heading1"), align=align, before=b_val, after=a_val, size=size_map.get(level, 28), bold=True, font=heading_font, is_en=is_en, keep_next=True, page_break_before=page_break_before)

def mk_toc(text, pg, level=1, font="B Nazanin", size=24, bold=None):
    p = mk_el(qn(W_NS, "p"))
    pPr = mk_sub(p, qn(W_NS, "pPr"))
    mk_sub(pPr, qn(W_NS, "pStyle"), {qn(W_NS, "val"): f"TOC{level}"})
    tabs = mk_sub(pPr, qn(W_NS, "tabs"))
    mk_sub(tabs, qn(W_NS, "tab"), {qn(W_NS, "val"): "right", qn(W_NS, "leader"): "dot", qn(W_NS, "pos"): "8778"})
    mk_sub(pPr, qn(W_NS, "bidi"))
    mk_sub(pPr, qn(W_NS, "spacing"), {qn(W_NS, "after"): "80"})
    if level == 2: mk_sub(pPr, qn(W_NS, "ind"), {qn(W_NS, "right"): "280"})
    elif level == 3: mk_sub(pPr, qn(W_NS, "ind"), {qn(W_NS, "right"): "560"})
    mk_sub(pPr, qn(W_NS, "jc"), {qn(W_NS, "val"): "right"})
    
    pr_rPr = mk_sub(pPr, qn(W_NS, "rPr"))
    mk_sub(pr_rPr, qn(W_NS, "rFonts"), {qn(W_NS, "ascii"): font, qn(W_NS, "hAnsi"): font, qn(W_NS, "cs"): font})
    mk_sub(pr_rPr, qn(W_NS, "sz"), {qn(W_NS, "val"): str(size)})
    mk_sub(pr_rPr, qn(W_NS, "szCs"), {qn(W_NS, "val"): str(size)})
    mk_sub(pr_rPr, qn(W_NS, "rtl"))
    mk_sub(pr_rPr, qn(W_NS, "lang"), {qn(W_NS, "val"): "fa-IR", qn(W_NS, "bidi"): "fa-IR"})
    
    is_b = (level == 1) if bold is None else bold
    r1 = mk_sub(p, qn(W_NS, "r"))
    r1Pr = mk_sub(r1, qn(W_NS, "rPr"))
    mk_sub(r1Pr, qn(W_NS, "rFonts"), {qn(W_NS, "ascii"): font, qn(W_NS, "eastAsia"): font, qn(W_NS, "hAnsi"): font, qn(W_NS, "cs"): font, qn(W_NS, "hint"): "cs"})
    mk_sub(r1Pr, qn(W_NS, "sz"), {qn(W_NS, "val"): str(size)})
    mk_sub(r1Pr, qn(W_NS, "szCs"), {qn(W_NS, "val"): str(size)})
    if is_b:
        mk_sub(r1Pr, qn(W_NS, "b"))
        mk_sub(r1Pr, qn(W_NS, "bCs"))
    mk_sub(r1Pr, qn(W_NS, "rtl"))
    mk_sub(r1Pr, qn(W_NS, "lang"), {qn(W_NS, "val"): "fa-IR", qn(W_NS, "bidi"): "fa-IR"})
    t1 = mk_sub(r1, qn(W_NS, "t"))
    t1.text = norm_fa(text)
    
    r2 = mk_sub(p, qn(W_NS, "r"))
    r2Pr = mk_sub(r2, qn(W_NS, "rPr"))
    mk_sub(r2Pr, qn(W_NS, "rFonts"), {qn(W_NS, "ascii"): font, qn(W_NS, "eastAsia"): font, qn(W_NS, "hAnsi"): font, qn(W_NS, "cs"): font, qn(W_NS, "hint"): "cs"})
    mk_sub(r2Pr, qn(W_NS, "sz"), {qn(W_NS, "val"): str(size)})
    mk_sub(r2Pr, qn(W_NS, "szCs"), {qn(W_NS, "val"): str(size)})
    if is_b:
        mk_sub(r2Pr, qn(W_NS, "b"))
        mk_sub(r2Pr, qn(W_NS, "bCs"))
    mk_sub(r2Pr, qn(W_NS, "rtl"))
    mk_sub(r2Pr, qn(W_NS, "lang"), {qn(W_NS, "val"): "fa-IR", qn(W_NS, "bidi"): "fa-IR"})
    mk_sub(r2, qn(W_NS, "tab"))
    t2 = mk_sub(r2, qn(W_NS, "t"))
    t2.text = to_fa(str(pg))
    return p

def mk_drawing(rId, cx, cy, title):
    p = mk_el(qn(W_NS, "p"))
    pPr = mk_sub(p, qn(W_NS, "pPr"))
    mk_sub(pPr, qn(W_NS, "keepNext"))
    mk_sub(pPr, qn(W_NS, "bidi"))
    mk_sub(pPr, qn(W_NS, "spacing"), {qn(W_NS, "before"): "160", qn(W_NS, "after"): "80"})
    mk_sub(pPr, qn(W_NS, "jc"), {qn(W_NS, "val"): "center"})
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
    for w in widths: mk_sub(grid, qn(W_NS, "gridCol"), {qn(W_NS, "w"): str(w)})

    for ri, r_data in enumerate(rows):
        tr = mk_sub(tbl, qn(W_NS, "tr"))
        trPr = mk_sub(tr, qn(W_NS, "trPr"))
        mk_sub(trPr, qn(W_NS, "cantSplit"))
        if ri == 0: mk_sub(trPr, qn(W_NS, "tblHeader"))
        for ci, cell_text in enumerate(r_data):
            tc = mk_sub(tr, qn(W_NS, "tc"))
            tcPr = mk_sub(tc, qn(W_NS, "tcPr"))
            w = widths[ci] if ci < len(widths) else widths[-1]
            mk_sub(tcPr, qn(W_NS, "tcW"), {qn(W_NS, "w"): str(w), qn(W_NS, "type"): "dxa"})
            mk_sub(tcPr, qn(W_NS, "vAlign"), {qn(W_NS, "val"): "center"})
            if ri == 0:
                mk_sub(tcPr, qn(W_NS, "shd"), {qn(W_NS, "val"): "clear", qn(W_NS, "color"): "auto", qn(W_NS, "fill"): "EAEAEA"})
                mk_sub(mk_sub(tcPr, qn(W_NS, "tcBorders")), qn(W_NS, "bottom"), {qn(W_NS, "val"): "single", qn(W_NS, "sz"): "8", qn(W_NS, "space"): "0", qn(W_NS, "color"): "000000"})
            
            clean_cell = str(cell_text).replace("<br/>", "\n").replace("<br>", "\n")
            lines = [l.strip() for l in clean_cell.split("\n")]
            align = "center" if (ri == 0 or ci > 0) else "right"
            cell_font = heading_font if ri == 0 else font
            default_bold = (ri == 0)

            for line_idx, line_txt in enumerate(lines):
                p = mk_sub(tc, qn(W_NS, "p"))
                pPr = mk_sub(p, qn(W_NS, "pPr"))
                mk_sub(pPr, qn(W_NS, "bidi"))
                mk_sub(pPr, qn(W_NS, "spacing"), {qn(W_NS, "after"): "0", qn(W_NS, "line"): "240", qn(W_NS, "lineRule"): "auto"})
                mk_sub(pPr, qn(W_NS, "jc"), {qn(W_NS, "val"): align})
                
                if not line_txt:
                    continue
                
                tokens = re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', line_txt)
                for tok in tokens:
                    if not tok: continue
                    is_b = default_bold
                    is_i = False
                    tok_clean = tok
                    if tok.startswith('**') and tok.endswith('**') and len(tok) >= 4:
                        is_b = True
                        tok_clean = tok[2:-2]
                    elif tok.startswith('*') and tok.endswith('*') and len(tok) >= 2:
                        is_i = True
                        tok_clean = tok[1:-1]
                    
                    tok_has_fa = any('\u0600' <= c <= '\u06FF' for c in tok_clean)
                    tok_has_en = any(c.isalpha() and ord(c) < 128 for c in tok_clean)
                    
                    if tok_has_en and not tok_has_fa:
                        tok_is_en = True
                        run_font = "Times New Roman"
                    else:
                        tok_is_en = False
                        run_font = cell_font
                    
                    p.append(mk_run(norm_fa(tok_clean), bold=is_b, italic=is_i, size=22, is_en=tok_is_en, font=run_font))
            
            if len(tc.findall(qn(W_NS, "p"))) == 0:
                p = mk_sub(tc, qn(W_NS, "p"))
                pPr = mk_sub(p, qn(W_NS, "pPr"))
                mk_sub(pPr, qn(W_NS, "bidi"))
    return tbl

def mk_pb():
    p = mk_el(qn(W_NS, "p"))
    mk_sub(mk_sub(p, qn(W_NS, "r")), qn(W_NS, "br"), {qn(W_NS, "type"): "page"})
    return p

def mk_divider_paras(num_txt, title_txt, heading_font="B Titr", page_break_before=False):
    p1 = mk_el(qn(W_NS, "p"))
    pPr1 = mk_sub(p1, qn(W_NS, "pPr"))
    if page_break_before: mk_sub(pPr1, qn(W_NS, "pageBreakBefore"))
    mk_sub(pPr1, qn(W_NS, "bidi"))
    mk_sub(pPr1, qn(W_NS, "spacing"), {qn(W_NS, "before"): "1200"})
    mk_sub(pPr1, qn(W_NS, "jc"), {qn(W_NS, "val"): "center"})
    p1.append(mk_run(num_txt, bold=True, size=32, font=heading_font))
    
    p2 = mk_el(qn(W_NS, "p"))
    pPr2 = mk_sub(p2, qn(W_NS, "pPr"))
    mk_sub(pPr2, qn(W_NS, "bidi"))
    mk_sub(pPr2, qn(W_NS, "spacing"), {qn(W_NS, "before"): "280"})
    mk_sub(pPr2, qn(W_NS, "jc"), {qn(W_NS, "val"): "center"})
    p2.append(mk_run(title_txt, bold=True, size=32, font=heading_font))
    return p1, p2

def mk_sect_p(sect):
    p = mk_el(qn(W_NS, "p"))
    pPr = mk_sub(p, qn(W_NS, "pPr"))
    pPr.append(sect)
    return p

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

print("build_full.py core loaded.")

# Table 1-1: Variables
TABLE_1_1 = [
    ["عنوان متغیر", "نقش متغیر", "نوع متغیر", "تعریف علمی-عملی", "نحوه اندازه‌گیری", "مقیاس"],
    ["نوع دستگاه ارتودنسی", "مستقل", "کیفی / اسمی", "سه مدالیته درمانی شامل کلیر الاینر، براکت سرامیکی و براکت فلزی ارائه شده در تصاویر استاندارد لبخند", "نمایش تصاویر دیجیتال استاندارد", "الاینر شفاف، براکت سرامیکی، براکت فلزی"],
    ["ادراک زیبایی (نمره جذابیت)", "وابسته", "کمی / پیوسته", "میزان جذابیت بصری و مطلوبیت زیباشناختی چهره و لبخند همراه با دستگاه از دیدگاه ارزیاب", "مقیاس دیداری پیوسته (VAS)", "۰ تا ۱۰"],
    ["سن ارزیاب", "زمینه‌ای", "کمی / پیوسته", "سن تقویمی شرکت‌کننده در زمان اجرای ارزیابی", "پرسشنامه دموگرافیک", "سال (عدد صحیح)"],
    ["جنسیت ارزیاب", "زمینه‌ای", "کیفی / اسمی", "جنسیت زیستی فرد ارزیاب", "پرسشنامه دموگرافیک", "مرد / زن"],
    ["سطح تحصیلات", "زمینه‌ای", "کیفی / رتبه‌ای", "بالاترین مقطع تحصیلی یا وضعیت تحصیلی جاری ارزیاب", "پرسشنامه دموگرافیک", "زیر دیپلم / دیپلم، دانشجو، کارشناسی، کارشناسی ارشد، دکتری و بالاتر"],
    ["سابقه درمان ارتودنسی", "زمینه‌ای", "کیفی / اسمی", "پیشینه دریافت هرگونه درمان ارتودنسی ثابت یا متحرک در گذشته", "پرسش مستقیم از ارزیاب", "دارد / ندارد"],
    ["توالی نمایش تصاویر", "کنترلی", "کیفی / اسمی", "ترتیب ارائه تصاویر سه دستگاه در جایگشت‌های تصادفی شش‌گانه", "تخصیص نرم‌افزاری تصادفی", "جایگشت‌های ۱ تا ۶"],
]

TABLE_0 = [
    ["کوته‌نوشت انگلیسی", "عنوان کامل انگلیسی", "معادل یا توضیح فارسی"],
    ["CAT", "Clear Aligner Therapy", "درمان با کلیر الاینر (الاینر شفاف)"],
    ["VAS", "Visual Analogue Scale", "مقیاس دیداری پیوسته (۰ تا ۱۰)"],
    ["CAD/CAM", "Computer-Aided Design / Manufacturing", "طراحی و ساخت به کمک رایانه"],
    ["DTP", "Digital Treatment Planning", "طرح درمان دیجیتال"],
    ["ANOVA", "Analysis of Variance", "تحلیل واریانس"],
    ["IQR", "Interquartile Range", "دامنه بین‌چارکی (چارک سوم منهای چارک اول)"],
    ["SD", "Standard Deviation", "انحراف معیار"],
    ["SE", "Standard Error", "خطای معیار میانگین"],
    ["ICC", "Intraclass Correlation Coefficient", "ضریب همبستگی درون‌رده‌ای (پایایی)"],
    ["DPI", "Dots Per Inch", "تراکم نقطه در هر اینچ (کیفیت تصویر)"],
    ["AI", "Artificial Intelligence", "هوش مصنوعی"],
    ["K-S", "Kolmogorov-Smirnov Test", "آزمون نرمالیتی کولموگروف-اسمیرنوف"],
    ["TUMS", "Tehran University of Medical Sciences", "دانشگاه علوم پزشکی تهران"],
]

TOC_ITEMS = [
    # Chapter 1
    (1, "فصل اول: کلیات و بیان مسئله", "۱۲"),
    (2, "۱-۱. مقدمه", "۱۲"),
    (2, "۱-۲. بیان مسئله و ضرورت پژوهش", "۱۲"),
    (2, "۱-۳. اهمیت و ارزش پژوهش", "۱۳"),
    (2, "۱-۴. اهداف پژوهش", "۱۳"),
    (2, "۱-۵. سوالات پژوهش", "۱۴"),
    (2, "۱-۶. فرضیات پژوهش", "۱۴"),
    (2, "۱-۷. تعریف واژه‌ها و اصطلاحات تخصصی", "۱۵"),
    (2, "۱-۸. جدول متغیرهای پژوهش", "۱۶"),
    # Chapter 2
    (1, "فصل دوم: بررسی متون", "۱۹"),
    (2, "۲-۱. مقدمه", "۱۹"),
    (2, "۲-۲. تاریخچه و تکامل دستگاه‌های ارتودنسی", "۱۹"),
    (2, "۲-۳. زیبایی‌شناسی لبخند و روان‌شناسی ادراک چهره", "۲۰"),
    (2, "۲-۴. براکت‌های فلزی معمولی: ویژگی‌ها، کارکرد و چالش‌های زیبایی", "۲۰"),
    (2, "۲-۵. براکت‌های سرامیکی: خواص نوری، همرنگی و محدودیت‌ها", "۲۱"),
    (2, "۲-۶. درمان با کلیر الاینر (Clear Aligner Therapy - CAT)", "۲۱"),
    (2, "۲-۷. شواهد تجربی پیرامون ادراک زیبایی دستگاه‌های ارتودنسی در جهان", "۲۲"),
    (2, "۲-۸. وضعیت درمان ارتودنسی و ادراک زیبایی در ایران", "۲۳"),
    (2, "۲-۹. ابزارهای سنجش ادراک زیبایی در پژوهش‌های دندانپزشکی", "۲۳"),
    (2, "۲-۱۰. کاربرد هوش مصنوعی و استانداردسازی تصاویر در مطالعات چهره", "۲۴"),
    (2, "۲-۱۱. جمع‌بندی و شکاف‌های پژوهشی موجود", "۲۴"),
    # Chapter 3
    (1, "فصل سوم: روش بررسی", "۲۷"),
    (2, "۳-۱. نوع پژوهش و طراحی مطالعه", "۲۷"),
    (2, "۳-۲. جامعه پژوهش و معیارهای انتخاب نمونه", "۲۷"),
    (2, "۳-۳. روش محاسبه و تعیین حجم نمونه", "۲۸"),
    (2, "۳-۴. متغیرهای پژوهش", "۲۸"),
    (2, "۳-۵. ابزار جمع‌آوری داده‌ها و پروتکل استانداردسازی تصاویر", "۲۸"),
    (2, "۳-۶. پروتکل تصادفی‌سازی توالی نمایش تصاویر (Randomization Sequence)", "۳۰"),
    (2, "۳-۷. مقیاس دیداری پیوسته (Visual Analogue Scale - VAS)", "۳۰"),
    (2, "۳-۸. روایی و پایایی ابزار سنجش", "۳۰"),
    (2, "۳-۹. ملاحظات اخلاقی", "۳۱"),
    (2, "۳-۱۰. روش‌های تجزیه و تحلیل آماری", "۳۱"),
    # Chapter 4
    (1, "فصل چهارم: یافته‌ها", "۳۵"),
    (2, "۴-۱. مقدمه", "۳۵"),
    (2, "۴-۲. ویژگی‌های جمعیت‌شناختی و متغیرهای زمینه‌ای", "۳۵"),
    (2, "۴-۳. بررسی تصادفی‌سازی و کنترل سوگیری توالی نمایش (Order Effect)", "۳۶"),
    (2, "۴-۴. توصیف شاخص‌های ادراک زیبایی دستگاه‌های ارتودنسی", "۳۷"),
    (2, "۴-۵. آزمون نرمالیتی توزیع داده‌ها (Normality Assessment)", "۳۹"),
    (2, "۴-۶. آزمون فرضیه اصلی: مقایسه ادراک زیبایی در میان سه دستگاه ارتودنسی", "۳۹"),
    (2, "۴-۷. تحلیل همبستگی ناپارامتری اسپیرمن بین دستگاه‌های ارتودنسی", "۴۰"),
    (2, "۴-۸. تحلیل زیرگروه‌های جمعیتی (Subgroup Stratification)", "۴۱"),
    (2, "۴-۹. خلاصه یافته‌های فصل چهارم", "۴۳"),
    # Chapter 5
    (1, "فصل پنجم: بحث و نتیجه‌گیری", "۴۵"),
    (2, "۵-۱. مقدمه", "۴۵"),
    (2, "۵-۲. تحلیل سلسله‌مراتب زیبایی دستگاه‌های ارتودنسی", "۴۵"),
    (2, "۵-۳. تحلیل همبستگی ادراک زیبایی میان دستگاه‌ها", "۴۶"),
    (2, "۵-۴. نقش متغیرهای جمعیت‌شناختی و پیشینه درمانی", "۴۷"),
    (2, "۵-۵. کنترل اثر توالی و اعتبار روش‌شناختی", "۴۸"),
    (2, "۵-۶. کاربردهای بالینی در بافت دندانپزشکی ایران", "۴۸"),
    (2, "۵-۷. نقاط قوت پژوهش", "۴۸"),
    (2, "۵-۸. محدودیت‌های پژوهش", "۴۹"),
    (2, "۵-۹. پیشنهادات برای پژوهش‌های آینده", "۴۹"),
    (2, "۵-۱۰. نتیجه‌گیری نهایی", "۵۰"),
    # References
    (1, "فهرست منابع و مآخذ", "۵۱"),
]

TABLES_TOC = [
    ("جدول ۱-۱: متغیرهای پژوهش", "۱۶"),
    ("جدول ۴-۱: توزیع فراوانی و درصد ویژگی‌های دموگرافیک و زمینه‌ای شرکت‌کنندگان (۳۴ = N)", "۳۵"),
    ("جدول ۴-۲: توزیع فراوانی جایگشت‌های تصادفی توالی نمایش تصاویر", "۳۷"),
    ("جدول ۴-۳: شاخص‌های آمار توصیفی نمرات ادراک زیبایی (VAS) دستگاه‌های ارتودنسی (۳۴ = N)", "۳۸"),
    ("جدول ۴-۴: نتایج تحلیل واریانس فریدمن و مقایسه‌های زوجی بونفرونی بین دستگاه‌های ارتودنسی", "۳۹"),
    ("جدول ۴-۵: ماتریس ضرایب همبستگی رتبه‌ای اسپیرمن میان نمرات زیبایی دستگاه‌های ارتودنسی", "۴۰"),
    ("جدول ۴-۶: مقایسه نمرات ادراک زیبایی دستگاه‌های ارتودنسی بر حسب جنسیت و سابقه درمان", "۴۲"),
]

FIGURES_TOC = [
    ("تصویر ۳-۱: نمای فرونتال لبخند مدل استاندارد در سه وضعیت کلیر الاینر، براکت سرامیکی و براکت فلزی", "۲۹"),
    ("نمودار ۴-۱: توزیع و مقایسه نمرات ادراک زیبایی (VAS) در میان سه دستگاه ارتودنسی", "۳۸"),
    ("نمودار ۴-۲: پایداری نمرات ادراک زیبایی در جایگاه‌های مختلف نمایش و رد اثر سوگیری توالی", "۳۷"),
    ("نمودار ۴-۳: ماتریس ضرایب همبستگی رتبه‌ای اسپیرمن میان نمرات زیبایی دستگاه‌ها", "۴۱"),
    ("نمودار ۴-۴: مقایسه نمرات ادراک زیبایی دستگاه‌ها به تفکیک جنسیت ارزیابان", "۴۳"),
]

print("Tables and TOC metadata defined.")

def assemble_body(root, font="B Nazanin", heading_font="B Titr"):
    orig_body = root.find(qn(W_NS, "body"))
    
    # 1. Extract 10 sectPr
    sect_0 = copy.deepcopy(orig_body[7].find(f".//{qn(W_NS, 'sectPr')}"))
    sect_1 = copy.deepcopy(orig_body[153].find(f".//{qn(W_NS, 'sectPr')}"))
    sect_2 = copy.deepcopy(orig_body[156].find(f".//{qn(W_NS, 'sectPr')}"))
    sect_3 = copy.deepcopy(orig_body[180].find(f".//{qn(W_NS, 'sectPr')}"))
    sect_4 = copy.deepcopy(orig_body[183].find(f".//{qn(W_NS, 'sectPr')}"))
    sect_5 = copy.deepcopy(orig_body[221].find(f".//{qn(W_NS, 'sectPr')}"))
    sect_6 = copy.deepcopy(orig_body[224].find(f".//{qn(W_NS, 'sectPr')}"))
    sect_7 = copy.deepcopy(orig_body[357].find(f".//{qn(W_NS, 'sectPr')}"))
    sect_8 = copy.deepcopy(orig_body[506].find(f".//{qn(W_NS, 'sectPr')}"))
    sect_9 = copy.deepcopy(orig_body[530])
    
    # 2. Extract drawings
    outer_tums = copy.deepcopy(orig_body[0])
    bismillah = copy.deepcopy(orig_body[8])
    inner_tums = copy.deepcopy(orig_body[10])
    en_inner_logo = copy.deepcopy(orig_body[520])
    en_outer_logo = copy.deepcopy(orig_body[526])

    new_body = mk_el(qn(W_NS, "body"))

    # ==================== SECTION 0: Outer Persian Cover ====================
    new_body.append(outer_tums)
    new_body.append(mk_p("دانشگاه علوم پزشکی و خدمات بهداشتی درمانی تهران", align="center", size=28, bold=True, font=heading_font, before=100))
    new_body.append(mk_p("معاونت پژوهشی - دانشکده دندانپزشکی\nگروه آموزشی ارتودانتیکس", align="center", size=24, bold=True, font=heading_font))
    new_body.append(mk_p("پایان‌نامه برای دریافت درجه دکتری عمومی دندانپزشکی (D.D.S)\nگروه ارتودنسی", align="center", size=24, font=font, before=200))
    new_body.append(mk_p("عنوان:\nبررسی ادراک زیبایی افراد عادی ایرانی در زمینه استفاده از کلیر الاینر و براکت سرامیکی و فلزی در سال ۱۴۰۵", align="center", size=28, bold=True, font=heading_font, before=300))
    new_body.append(mk_p("نگارش و تدوین:\nامیرحسین عبادی\nشماره دانشجویی: ۴۰۱۱۱۲۷۲۰۴۳", align="center", size=26, bold=True, font=font, before=200))
    new_body.append(mk_p("اساتید راهنما:\nجناب آقای دکتر سید امیرحسین میرهاشمی (استاد و متخصص ارتودانتیکس - استاد راهنمای اول)\nسرکار خانم دکتر عاطفه صفارشاهرودی (دانشیار و متخصص ارتودانتیکس - استاد راهنمای دوم)\n\nاستاد مشاور روش‌شناسی و آمار:\nجناب آقای دکتر محمدجواد خرازی‌فرد", align="center", size=22, font=font, before=200))
    new_body.append(mk_p("سال دفاع: ۱۴۰۵", align="center", size=24, font=font, before=200))
    
    new_body.append(mk_sect_p(sect_0))

    # ==================== SECTION 1: Prelims + Chapter 1 ====================
    new_body.append(bismillah)
    new_body.append(mk_pb())
    new_body.append(inner_tums)
    new_body.append(mk_p("دانشگاه علوم پزشکی و خدمات بهداشتی درمانی تهران\nمعاونت پژوهشی - دانشکده دندانپزشکی\nگروه آموزشی ارتودانتیکس", align="center", size=24, bold=True, font=heading_font))
    new_body.append(mk_p("عنوان:\nبررسی ادراک زیبایی افراد عادی ایرانی در زمینه استفاده از کلیر الاینر و براکت سرامیکی و فلزی در سال ۱۴۰۵", align="center", size=28, bold=True, font=heading_font, before=200))
    new_body.append(mk_p("پایان‌نامه برای دریافت درجه دکتری عمومی دندانپزشکی (D.D.S)\nگروه ارتودنسی", align="center", size=24, font=font, before=200))
    new_body.append(mk_p("نگارنده: امیرحسین عبادی\nشماره دانشجویی: ۴۰۱۱۱۲۷۲۰۴۳\n\nاساتید راهنما:\nدکتر سید امیرحسین میرهاشمی (استاد و متخصص ارتودانتیکس - استاد راهنمای اول)\nدکتر عاطفه صفارشاهرودی (دانشیار و متخصص ارتودانتیکس - استاد راهنمای دوم)\n\nاستاد مشاور روش‌شناسی و آمار:\nدکتر محمدجواد خرازی‌فرد", align="center", size=22, font=font, before=200))
    new_body.append(mk_p("سال دفاع: ۱۴۰۵", align="center", size=24, font=font, before=200))
    new_body.append(mk_pb())

    # Declaration
    new_body.append(mk_heading(1, "اظهارنامه دانشجو و تعهدنامه اخلاق پژوهش", font=font, heading_font=heading_font))
    new_body.append(mk_p("موضوع پایان‌نامه: بررسی ادراک زیبایی افراد عادی ایرانی در زمینه استفاده از کلیر الاینر و براکت سرامیکی و فلزی در سال ۱۴۰۵", bold=True, font=font, before=140))
    new_body.append(mk_p("اینجانب امیرحسین عبادی دانشجوی دوره دکتری عمومی دندانپزشکی ورودی سال ۱۳۹۸ دانشکده دندانپزشکی دانشگاه علوم پزشکی تهران، با شماره دانشجویی ۴۰۱۱۱۲۷۲۰۴۳، بدین‌وسیله متعهد می‌شوم که کلیه اطلاعات و مطالب ارائه‌شده در این پایان‌نامه حاصل پژوهش اصیل اینجانب تحت راهنمایی اساتید محترم راهنما بوده و از هرگونه سرقت علمی، داده‌سازی، و تحریف پرهیز کامل به عمل آمده است.", font=font, before=100))
    new_body.append(mk_p("به استناد مصوبه‌ی کمیته اخلاق در پژوهش‌های زیست‌پزشکی دانشگاه علوم پزشکی تهران، کلیه موازین حقوقی، محرمانگی اطلاعات، و رضایت آگاهانه داوطلبان رعایت گردیده است.", font=font, before=100))
    new_body.append(mk_p("امضاء دانشجو:                                                                تاریخ: ....................", font=font, before=300))
    new_body.append(mk_pb())

    # Copyright
    new_body.append(mk_heading(1, "حق چاپ، تکثیر و مالکیت نتایج", font=font, heading_font=heading_font))
    new_body.append(mk_p("۱- کلیه حقوق مادی و معنوی ناشی از این پایان‌نامه متعلق به دانشگاه علوم پزشکی و خدمات بهداشتی درمانی تهران و دانشکده دندانپزشکی می‌باشد.", font=font, before=140))
    new_body.append(mk_p("۲- هرگونه انتشار مقاله، کتاب یا ارائه در کنگره‌ها مستلزم ذکر صریح نام دانشگاه علوم پزشکی تهران و درج نام اساتید راهنما و مشاور به عنوان نویسندگان اثر می‌باشد.", font=font, before=100))
    new_body.append(mk_p("۳- هرگونه نسخه‌برداری یا انتشار عمومی تمام یا بخشی از پایان‌نامه بدون اخذ مجوز کتبی از معاونت پژوهشی دانشکده دندانپزشکی ممنوع و مشمول پیگرد قانونی است.", font=font, before=100))
    new_body.append(mk_pb())

    # Dedication & Acknowledgments
    new_body.append(mk_heading(1, "تقدیم", font=font, heading_font=heading_font, before=240, after=120))
    new_body.append(mk_p("تقدیم به پدر و مادر مهربانم، که مهر بی‌دریغ، دعای خیر و ایثار بی‌پایان‌شان بزرگترین سرمایه زندگی و پشتیبان همیشگی من در تمامی لحظات تحصیل بوده است.", align="center", size=24, font=font, before=80, after=280, line=300))
    new_body.append(mk_heading(1, "سپاسگزاری", font=font, heading_font=heading_font, before=200, after=120))
    new_body.append(mk_p("بر خود واجب می‌دانم مراتب امتنان و سپاسگزاری قلبی خود را به پیشگاه اساتید ارجمندم تقدیم نمایم:", align="both", font=font, size=24, before=40, after=80, line=300))
    new_body.append(mk_p("• جناب آقای دکتر سید امیرحسین میرهاشمی، مجری اصلی پژوهش و استاد راهنمای اول، که با درایت، بزرگواری و هدایت‌های عالمانه چراغ راه من در اجرای این رساله بودند.", align="both", indent=0, font=font, size=24, before=40, after=60, line=300))
    new_body.append(mk_p("• سرکار خانم دکتر عاطفه صفارشاهرودی، استاد راهنمای دوم، که با همراهی صمیمانه، دقت‌نظر علمی و پیگیری‌های بی‌دریغ مایه دلگرمی بودند.", align="both", indent=0, font=font, size=24, before=40, after=60, line=300))
    new_body.append(mk_p("• جناب آقای دکتر محمدجواد خرازی‌فرد، استاد مشاور متدولوژی و آمار، که با دانش سرشار در اپیدمیولوژی و تحلیل داده‌ها، این مطالعه را به استانداردهای بالای پژوهشی رساندند.", align="both", indent=0, font=font, size=24, before=40, after=60, line=300))
    new_body.append(mk_p("• همچنین از داوطلبان گرامی که با مشارکت صمیمانه خود اجرای این پژوهش را ممکن ساختند، صمیمانه سپاسگزارم.", align="both", indent=0, font=font, size=24, before=40, after=60, line=300))
    new_body.append(mk_pb())

    # Persian Abstract
    prelims_blocks = parse_md(os.path.join(CHAP_DIR, "prelims.md"))
    new_body.append(mk_heading(1, "چکیده", font=font, heading_font=heading_font, before=200, after=120))
    
    # Extract abstract paragraphs from prelims
    in_abs = False
    for b in prelims_blocks:
        if b[0] == "h2" and "چکیده" in b[1]:
            in_abs = True
            continue
        if in_abs:
            if b[0] in ("h2", "page_break"): break
            if b[0] == "p" and any(k in b[1] for k in ["زمینه و هدف", "روش بررسی", "یافته‌ها", "نتیجه‌گیری", "واژه‌های کلیدی"]):
                new_body.append(mk_p(b[1], font=font, size=23, before=20, after=60, line=280))
    new_body.append(mk_pb())

    # Table 0 (Abbreviations)
    new_body.append(mk_heading(1, "فهرست علائم و اختصارات", font=font, heading_font=heading_font))
    new_body.append(mk_table(TABLE_0, widths=[1800, 3700, 3724], font=font, heading_font=heading_font))
    new_body.append(mk_pb())

    # TOC
    new_body.append(mk_heading(1, "فهرست مطالب", font=font, heading_font=heading_font))
    for lvl, txt, pg in TOC_ITEMS:
        new_body.append(mk_toc(txt, pg, level=lvl, font=font))
    new_body.append(mk_pb())

    # List of Tables
    new_body.append(mk_heading(1, "فهرست جداول", font=font, heading_font=heading_font))
    for txt, pg in TABLES_TOC:
        new_body.append(mk_toc(txt, pg, level=1, font=font, size=21, bold=False))
    new_body.append(mk_pb())

    # List of Figures
    new_body.append(mk_heading(1, "فهرست شکل‌ها", font=font, heading_font=heading_font))
    for txt, pg in FIGURES_TOC:
        new_body.append(mk_toc(txt, pg, level=1, font=font, size=21, bold=False))

    # Chapter 1
    ch1_blocks = parse_md(os.path.join(CHAP_DIR, "ch01_introduction.md"))
    for b in ch1_blocks:
        if b[0] == "h1":
            new_body.append(mk_heading(1, b[1], font=font, heading_font=heading_font, page_break_before=True))
        elif b[0] == "h2":
            new_body.append(mk_heading(2, b[1], font=font, heading_font=heading_font))
        elif b[0] == "h3":
            new_body.append(mk_heading(3, b[1], font=font, heading_font=heading_font))
        elif b[0] == "p":
            new_body.append(mk_p(b[1], font=font, indent=400, before=60, after=120))
        elif b[0] == "page_break":
            new_body.append(mk_pb())

    # Table 1-1
    new_body.append(mk_heading(2, "۱-۸. جدول متغیرهای پژوهش", font=font, heading_font=heading_font))
    new_body.append(mk_p("جدول ۱-۱: متغیرهای پژوهش", align="center", size=24, bold=True, font=heading_font, before=140, after=80))
    new_body.append(mk_table(TABLE_1_1, widths=[1400, 900, 1000, 2624, 1300, 2000], font=font, heading_font=heading_font))

    # End Section 1
    new_body.append(mk_sect_p(sect_1))

    # ==================== SECTION 2: Chapter 2 Divider ====================
    p_d2_1, p_d2_2 = mk_divider_paras("فصل دوم", "بررسی متون", heading_font=heading_font)
    new_body.append(p_d2_1)
    new_body.append(p_d2_2)
    new_body.append(mk_sect_p(sect_2))

    # ==================== SECTION 3: Chapter 2 Body ====================
    ch2_blocks = parse_md(os.path.join(CHAP_DIR, "ch02_literature_review.md"))
    for b in ch2_blocks:
        if b[0] == "h1":
            new_body.append(mk_heading(1, b[1], font=font, heading_font=heading_font))
        elif b[0] == "h2":
            new_body.append(mk_heading(2, b[1], font=font, heading_font=heading_font))
        elif b[0] == "h3":
            new_body.append(mk_heading(3, b[1], font=font, heading_font=heading_font))
        elif b[0] == "p":
            new_body.append(mk_p(b[1], font=font, indent=400, before=60, after=120))
        elif b[0] == "page_break":
            new_body.append(mk_pb())
    new_body.append(mk_sect_p(sect_3))

    # ==================== SECTION 4: Chapter 3 Divider ====================
    p_d3_1, p_d3_2 = mk_divider_paras("فصل سوم", "مواد و روش‌ها", heading_font=heading_font)
    new_body.append(p_d3_1)
    new_body.append(p_d3_2)
    new_body.append(mk_sect_p(sect_4))

    # ==================== SECTION 5: Chapter 3 Body ====================
    ch3_blocks = parse_md(os.path.join(CHAP_DIR, "ch03_materials_and_methods.md"))
    for b in ch3_blocks:
        if b[0] == "h1":
            new_body.append(mk_heading(1, b[1], font=font, heading_font=heading_font))
        elif b[0] == "h2":
            new_body.append(mk_heading(2, b[1], font=font, heading_font=heading_font))
        elif b[0] == "h3":
            new_body.append(mk_heading(3, b[1], font=font, heading_font=heading_font))
        elif b[0] == "figure":
            # Fig 3-1: appliances composite
            new_body.append(mk_drawing("rId15", 5600000, 1349342, "Figure_3_1"))
            new_body.append(mk_p(b[1][1], align="center", size=24, bold=True, font=heading_font, before=80, after=160))
        elif b[0] == "p":
            new_body.append(mk_p(b[1], font=font, indent=400, before=60, after=120))
        elif b[0] == "page_break":
            new_body.append(mk_pb())
    new_body.append(mk_sect_p(sect_5))

    # ==================== SECTION 6: Chapter 4 Divider ====================
    p_d4_1, p_d4_2 = mk_divider_paras("فصل چهارم", "یافته‌ها و نتایج پژوهش", heading_font=heading_font)
    new_body.append(p_d4_1)
    new_body.append(p_d4_2)
    new_body.append(mk_sect_p(sect_6))

    # ==================== SECTION 7: Chapter 4 Body + Chapter 5 Divider ====================
    ch4_blocks = parse_md(os.path.join(CHAP_DIR, "ch04_findings.md"))
    for b in ch4_blocks:
        if b[0] == "h1":
            new_body.append(mk_heading(1, b[1], font=font, heading_font=heading_font))
        elif b[0] == "h2":
            new_body.append(mk_heading(2, b[1], font=font, heading_font=heading_font))
        elif b[0] == "h3":
            new_body.append(mk_heading(3, b[1], font=font, heading_font=heading_font))
        elif b[0] == "caption":
            new_body.append(mk_p(b[1], align="center", size=24, bold=True, font=heading_font, before=140, after=80))
        elif b[0] == "table":
            nc = max(len(r) for r in b[1]) if b[1] else 1
            if b[1] and b[1][0] and b[1][0][0] == "کد جایگشت":
                tw = [1200, 5000, 1500, 1524]
            elif nc == 4: tw = [2400, 2600, 2100, 2124]
            elif nc == 5: tw = [1000, 3600, 1400, 1400, 1824]
            elif nc == 11: tw = [1600, 760, 760, 760, 760, 760, 760, 760, 760, 760, 1324]
            elif nc == 7: tw = [1600, 2400, 1000, 1000, 1000, 1200, 1024]
            elif nc == 6: tw = [1600, 1600, 1200, 1600, 1600, 1624]
            else: tw = [int(9224/nc)] * nc
            new_body.append(mk_table(b[1], widths=tw, font=font, heading_font=heading_font))
        elif b[0] == "figure":
            f_name, f_cap = b[1]
            if "fig4_1" in f_name:
                new_body.append(mk_drawing("rId16", 5600000, 3989306, "Figure_4_1"))
            elif "fig4_2" in f_name:
                new_body.append(mk_drawing("rId17", 5600000, 3459279, "Figure_4_2"))
            elif "fig4_4" in f_name:
                new_body.append(mk_drawing("rId19", 5600000, 5034028, "Figure_4_3"))
            elif "fig4_3" in f_name:
                new_body.append(mk_drawing("rId18", 5600000, 3551090, "Figure_4_4"))
            new_body.append(mk_p(f_cap, align="center", size=24, bold=True, font=heading_font, before=80, after=160))
        elif b[0] == "p":
            if b[1].startswith("*یادداشت:") or b[1].startswith("*نکته:"):
                new_body.append(mk_p(b[1], font=font, size=22, indent=0, before=40, after=140, align="both"))
            else:
                new_body.append(mk_p(b[1], font=font, indent=400, before=60, after=120))
        elif b[0] == "page_break":
            new_body.append(mk_pb())

    # Chapter 5 divider page
    p_d5_1, p_d5_2 = mk_divider_paras("فصل پنجم", "بحث و نتیجه‌گیری", heading_font=heading_font, page_break_before=True)
    new_body.append(p_d5_1)
    new_body.append(p_d5_2)
    new_body.append(mk_sect_p(sect_7))

    # ==================== SECTION 8: Chapter 5 Body + References ====================
    ch5_blocks = parse_md(os.path.join(CHAP_DIR, "ch05_discussion.md"))
    for b in ch5_blocks:
        if b[0] == "h1":
            new_body.append(mk_heading(1, b[1], font=font, heading_font=heading_font))
        elif b[0] == "h2":
            new_body.append(mk_heading(2, b[1], font=font, heading_font=heading_font))
        elif b[0] == "h3":
            new_body.append(mk_heading(3, b[1], font=font, heading_font=heading_font))
        elif b[0] == "p":
            new_body.append(mk_p(b[1], font=font, indent=400, before=60, after=120))
        elif b[0] == "page_break":
            new_body.append(mk_pb())

    # References
    ref_blocks = parse_md(os.path.join(CHAP_DIR, "references.md"))
    new_body.append(mk_heading(1, "فهرست منابع و مآخذ", font=font, heading_font=heading_font, page_break_before=True))
    for b in ref_blocks:
        if b[0] == "p":
            new_body.append(mk_p(b[1], align="left", is_en=True, size=22, before=40, after=80, line=240, hanging=454, font="Times New Roman"))

    new_body.append(mk_sect_p(sect_8))

    # ==================== SECTION 9: English Matter ====================
    en_blocks = parse_md(os.path.join(CHAP_DIR, "english_matter.md"))
    new_body.append(mk_heading(1, "Declaration of Originality", is_en=True, heading_font="Times New Roman", font="Times New Roman"))
    new_body.append(mk_p("Hereby I declare that the present thesis entitled \"Iranian Laypeople's Esthetic Perception of Clear Aligners, Ceramic Brackets and Metal Brackets in 2026\" is the result of my own independent research conducted at the Department of Orthodontics, School of Dentistry, Tehran University of Medical Sciences.", align="left", is_en=True, size=24, before=140, font="Times New Roman"))
    new_body.append(mk_p("I also declare that no part of this thesis has been submitted for any other degree or diploma at any other university or institution, and that all sources and literature utilized herein have been fully cited according to standard scientific ethics.", align="left", is_en=True, size=24, before=100, font="Times New Roman"))
    new_body.append(mk_p("Student: Amirhossein Ebadi                                    Signature: ........................................", align="left", is_en=True, size=24, before=300, font="Times New Roman"))
    new_body.append(mk_pb())

    new_body.append(mk_heading(1, "Abstract", is_en=True, heading_font="Times New Roman", font="Times New Roman"))
    new_body.append(mk_p("Iranian Laypeople's Esthetic Perception of Clear Aligners, Ceramic Brackets and Metal Brackets in 2026", align="center", is_en=True, size=26, bold=True, before=100, after=200, font="Times New Roman"))
    
    in_en_abs = False
    for b in en_blocks:
        if b[0] == "h2" and "Abstract" in b[1]:
            in_en_abs = True
            continue
        if in_en_abs:
            if b[0] in ("h2", "page_break"): break
            if b[0] == "p" and not b[1].startswith("**Title:"):
                new_body.append(mk_p(b[1], align="left", is_en=True, size=22, before=60, after=80, line=240, font="Times New Roman"))
    new_body.append(mk_pb())

    # English Inner Cover
    new_body.append(en_inner_logo)
    new_body.append(mk_p("Tehran University of Medical Sciences\nSchool of Dentistry\nDepartment of Orthodontics", align="center", is_en=True, size=24, bold=True, font="Times New Roman"))
    new_body.append(mk_p("A Thesis Submitted in Partial Fulfillment of the Requirements for the Degree of\nDoctor of Dental Surgery (D.D.S.)", align="center", is_en=True, size=22, font="Times New Roman", before=160))
    new_body.append(mk_p("Title:\nIranian Laypeople's Esthetic Perception of Clear Aligners, Ceramic Brackets and Metal Brackets in 2026", align="center", is_en=True, size=28, bold=True, font="Times New Roman", before=240))
    new_body.append(mk_p("By:\nAmirhossein Ebadi\nStudent ID: 40111272043\n\nSupervisors:\nDr. Seyed Amirhossein Mirhashemi (Professor of Orthodontics - First Supervisor)\nDr. Atefeh Saffar Shahroudi (Associate Professor of Orthodontics - Second Supervisor)\n\nMethodology & Biostatistics Consultant:\nDr. Mohammad Javad Kharazifard", align="center", is_en=True, size=22, font="Times New Roman", before=200))
    new_body.append(mk_p("Year of Defense: 2026", align="center", is_en=True, size=22, font="Times New Roman", before=200))
    new_body.append(mk_pb())

    # English Outer Cover
    new_body.append(en_outer_logo)
    new_body.append(mk_p("Tehran University of Medical Sciences\nSchool of Dentistry\nDepartment of Orthodontics", align="center", is_en=True, size=24, bold=True, font="Times New Roman"))
    new_body.append(mk_p("Title:\nIranian Laypeople's Esthetic Perception of Clear Aligners, Ceramic Brackets and Metal Brackets in 2026", align="center", is_en=True, size=28, bold=True, font="Times New Roman", before=260))
    new_body.append(mk_p("A Thesis Submitted in Partial Fulfillment of the Requirements for the Degree of\nDoctor of Dental Surgery (D.D.S.)", align="center", is_en=True, size=22, font="Times New Roman", before=200))
    new_body.append(mk_p("By:\nAmirhossein Ebadi\n\nSupervisors:\nDr. Seyed Amirhossein Mirhashemi\nDr. Atefeh Saffar Shahroudi\n\nConsultant:\nDr. Mohammad Javad Kharazifard", align="center", is_en=True, size=22, font="Times New Roman", before=200))
    new_body.append(mk_p("Year of Defense: 2026", align="center", is_en=True, size=22, font="Times New Roman", before=200))

    new_body.append(sect_9)
    return new_body

print("assemble_body function defined.")

def pack_docx(template_docx, output_docx, new_body_elem):
    # Read template zip
    zip_dict = {}
    with zipfile.ZipFile(template_docx, 'r') as z:
        for name in z.namelist():
            zip_dict[name] = z.read(name)
            
    # Replace media images
    img_map = {
        "word/media/image3.png": os.path.join(FIG_DIR, "fig3_1_appliances_composite.png"),
        "word/media/image4.png": os.path.join(FIG_DIR, "fig4_1_vas_attractiveness.png"),
        "word/media/image5.png": os.path.join(FIG_DIR, "fig4_2_sequence_randomization.png"),
        "word/media/image6.png": os.path.join(FIG_DIR, "fig4_3_gender_stratification.png"),
        "word/media/image7.png": os.path.join(FIG_DIR, "fig4_4_spearman_correlation.png"),
    }
    for z_path, local_path in img_map.items():
        if os.path.exists(local_path):
            with open(local_path, "rb") as f:
                zip_dict[z_path] = f.read()

    # Reconstruct document.xml
    orig_doc_xml = zip_dict["word/document.xml"]
    doc_tree = etree.fromstring(orig_doc_xml)
    old_body = doc_tree.find(qn(W_NS, "body"))
    doc_tree.replace(old_body, new_body_elem)
    
    zip_dict["word/document.xml"] = etree.tostring(doc_tree, encoding="utf-8", xml_declaration=True, standalone="yes")

    # Write out new docx
    with zipfile.ZipFile(output_docx, "w", compression=zipfile.ZIP_DEFLATED) as z_out:
        for name, data in zip_dict.items():
            z_out.writestr(name, data)
    print(f"Saved: {output_docx}")

def inject_comments(docx_in, docx_out):
    # Copy comments XML files from Zahra commented
    zip_dict = {}
    with zipfile.ZipFile(docx_in, 'r') as z:
        for name in z.namelist():
            zip_dict[name] = z.read(name)
            
    with zipfile.ZipFile(ZAHRA_COMM, 'r') as zc:
        for name in zc.namelist():
            if "comment" in name.lower():
                zip_dict[name] = zc.read(name)
        orig_rels = zc.read("word/_rels/document.xml.rels")
        orig_ct = zc.read("[Content_Types].xml")
        
    zip_dict["word/_rels/document.xml.rels"] = orig_rels
    zip_dict["[Content_Types].xml"] = orig_ct
    
    # Custom comments.xml for Ilya
    c_root = etree.Element(qn(W_NS, "comments"), nsmap={"w": W_NS, "w14": "http://schemas.microsoft.com/office/word/2010/wordml"})
    
    comments = [
        (1, "دکتر سید امیرحسین میرهاشمی", "SM", "نکته کلیدی استاد راهنما: برتری معنادار کلیر الاینر در تمام مقایسه‌ها با P < ۰٫۰۰۱ تایید گردید."),
        (2, "دکتر محمدجواد خرازی‌فرد", "MK", "بررسی روش‌شناسی استاد مشاور: مقدار P = ۰٫۶۲۷ تاییدکننده عدم وجود اثر تقدم و تاخر و خستگی ارزیاب است."),
        (3, "دکتر عاطفه صفارشاهرودی", "AS", "یافته برجسته بالینی: همبستگی مثبت معنادار میان الاینر و براکت سرامیکی نشان‌دهنده ترجیح مشترک استتار دیداری در متقاضیان درمان است.")
    ]
    for cid, author, init, ctext in comments:
        c = etree.SubElement(c_root, qn(W_NS, "comment"), {
            qn(W_NS, "id"): str(cid),
            qn(W_NS, "author"): author,
            qn(W_NS, "date"): "2026-10-27T10:00:00Z",
            qn(W_NS, "initials"): init
        })
        p = etree.SubElement(c, qn(W_NS, "p"))
        pPr = etree.SubElement(p, qn(W_NS, "pPr"))
        etree.SubElement(pPr, qn(W_NS, "pStyle"), {qn(W_NS, "val"): "CommentText"})
        rPr = etree.SubElement(pPr, qn(W_NS, "rPr"))
        etree.SubElement(rPr, qn(W_NS, "rFonts"), {qn(W_NS, "ascii"): "B Nazanin", qn(W_NS, "cs"): "B Nazanin"})
        etree.SubElement(rPr, qn(W_NS, "rtl"))
        r = etree.SubElement(p, qn(W_NS, "r"))
        etree.SubElement(etree.SubElement(r, qn(W_NS, "rPr")), qn(W_NS, "rtl"))
        t = etree.SubElement(r, qn(W_NS, "t"))
        t.text = ctext
        
    zip_dict["word/comments.xml"] = etree.tostring(c_root, encoding="utf-8", xml_declaration=True, standalone="yes")

    with zipfile.ZipFile(docx_out, "w", compression=zipfile.ZIP_DEFLATED) as z_out:
        for name, data in zip_dict.items():
            z_out.writestr(name, data)
    print(f"Saved commented: {docx_out}")

def main():
    print("--- 1. Parsing Template ---")
    with zipfile.ZipFile(ZAHRA, 'r') as z:
        template_doc_xml = z.read("word/document.xml")
    root_template = etree.fromstring(template_doc_xml)

    print("--- 2. Building BNazanin Clean ---")
    body_bnazanin = assemble_body(root_template, font="B Nazanin", heading_font="B Titr")
    docx_bnazanin = os.path.join(FINAL_DIR, "TUMS_Thesis_Ilya_v1_BNazanin_clean.docx")
    pack_docx(ZAHRA, docx_bnazanin, body_bnazanin)

    print("--- 3. Building IRNazanin Clean ---")
    body_irnazanin = assemble_body(root_template, font="IRNazanin", heading_font="IRTitr")
    docx_irnazanin = os.path.join(FINAL_DIR, "TUMS_Thesis_Ilya_v1_IRNazanin_clean.docx")
    pack_docx(ZAHRA, docx_irnazanin, body_irnazanin)

    print("--- 4. Building Commented Version ---")
    docx_commented = os.path.join(FINAL_DIR, "TUMS_Thesis_Ilya_v1_BNazanin_commented.docx")
    inject_comments(docx_bnazanin, docx_commented)

    print("--- 5. Compiling to PDF via LibreOffice ---")
    cmd = [
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        "--headless",
        "--convert-to", "pdf",
        "--outdir", FINAL_DIR,
        docx_bnazanin,
        docx_irnazanin,
        docx_commented
    ]
    subprocess.run(cmd, check=True)
    print("PDF compilation complete.")

    print("--- 6. Rendering Audit Screenshots ---")
    pdf_bnazanin = os.path.join(FINAL_DIR, "TUMS_Thesis_Ilya_v1_BNazanin_clean.pdf")
    ppm_cmd = ["pdftoppm", "-png", "-r", "150", "-f", "1", "-l", "20", pdf_bnazanin, os.path.join(AUDIT_DIR, "p")]
    subprocess.run(ppm_cmd, check=True)
    print("Audit screenshots rendered.")

if __name__ == "__main__":
    main()
