# -*- coding: utf-8 -*-
"""
build_thesis_docx.py - Complete Master Builder for Amirhossein Ebadi (Ilya) Thesis
Generates production-grade TUMS DOCX files (BNazanin, IRNazanin, Commented) and PDF.
"""

import os
import re
import sys
import shutil
import zipfile
import subprocess
from lxml import etree
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = "/Users/mamthenebo/Me/projects/appliance-survey-v1"
THESIS_DIR = os.path.join(BASE_DIR, "thesis/01_thesis_ilia")
GOLDEN_SKELETON = "/Users/mamthenebo/Me/friends/zahpar/05_compilation_tools/thesis_factory/template/tums_v13_golden_skeleton.docx"
FINAL_V1_DIR = os.path.join(THESIS_DIR, "final_v1")
os.makedirs(FINAL_V1_DIR, exist_ok=True)

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NSMAP = {"w": W_NS}

EN2FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

def to_fa_digits(text: str) -> str:
    if not text:
        return ""
    return text.translate(EN2FA)

def normalize_text_fa(text: str) -> str:
    if not text:
        return ""
    t = text.translate(EN2FA)
    t = re.sub(r'([۰-۹])\.([۰-۹])', r'\1٫\2', t)
    t = re.sub(r'([۰-۹])/([۰-۹])', r'\1٫\2', t)
    return t

def set_cell_margins(cell, top=120, bottom=120, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex="F2F2F2"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    tcPr.append(shd)

def apply_apa_3line_table(table):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    if tblPr.find(qn('w:bidiVisual')) is None:
        tblPr.append(parse_xml(f'<w:bidiVisual {nsdecls("w")}/>'))
    
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="9000" w:type="dxa"/>')
        tblPr.append(tblW)
    else:
        tblW.set(qn('w:w'), '9000')
        tblW.set(qn('w:type'), 'dxa')

    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideH w:val="none"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

    for i, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if i == 0:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            for cell in row.cells:
                set_cell_shading(cell, "EAEAEA")
                tcPr = cell._tc.get_or_add_tcPr()
                tcBorders = parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                    f'</w:tcBorders>'
                )
                tcPr.append(tcBorders)

def add_p(doc, text="", align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=0, space_after=140, line_spacing=1.15, first_indent=0, is_bidi=True):
    p = doc.add_paragraph()
    p.alignment = align
    pPr = p._p.get_or_add_pPr()
    if is_bidi and pPr.find(qn('w:bidi')) is None:
        pPr.append(parse_xml(f'<w:bidi {nsdecls("w")}/>'))
    
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if first_indent > 0:
        p.paragraph_format.first_line_indent = Pt(first_indent)

    if text:
        add_runs_to_paragraph(p, text)
    return p

def add_runs_to_paragraph(p, text):
    tokens = re.split(r'(\*\*[^*]+\*\*|\([0-9\u06F0-\u06F9\s,\u060C\-\u2013]+\))', text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith('**') and tok.endswith('**'):
            inner = tok[2:-2]
            r = p.add_run(normalize_text_fa(inner))
            r.bold = True
        elif tok.startswith('(') and tok.endswith(')') and any(c in '0123456789۰۱۲۳۴۵۶۷۸۹' for c in tok):
            r = p.add_run(to_fa_digits(tok))
            rPr = r._r.get_or_add_rPr()
            rFonts = rPr.find(qn('w:rFonts'))
            if rFonts is None:
                rFonts = parse_xml(f'<w:rFonts {nsdecls("w")} w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="IRNazanin"/>')
                rPr.append(rFonts)
            else:
                rFonts.set(qn('w:ascii'), 'Times New Roman')
                rFonts.set(qn('w:hAnsi'), 'Times New Roman')
            rtl = rPr.find(qn('w:rtl'))
            if rtl is not None:
                rPr.remove(rtl)
            rPr.append(parse_xml(f'<w:rtl {nsdecls("w")} w:val="0"/>'))
        else:
            p.add_run(normalize_text_fa(tok))

def add_ch_heading(doc, text):
    p = add_p(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=400, space_after=240, line_spacing=1.3)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:keepNext {nsdecls("w")}/>'))
    for r in p.runs:
        r.bold = True
        r.font.size = Pt(16)
    return p

def add_sec_heading(doc, text):
    p = add_p(doc, text, align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=280, space_after=140, line_spacing=1.2)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:keepNext {nsdecls("w")}/>'))
    for r in p.runs:
        r.bold = True
        r.font.size = Pt(14)
    return p

def add_subsec_heading(doc, text):
    p = add_p(doc, text, align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=200, space_after=100, line_spacing=1.15)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:keepNext {nsdecls("w")}/>'))
    for r in p.runs:
        r.bold = True
        r.font.size = Pt(13)
    return p

def add_table_caption(doc, text):
    p = add_p(doc, text, align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=200, space_after=80)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:keepNext {nsdecls("w")}/>'))
    for r in p.runs:
        r.bold = True
        r.font.size = Pt(12)
    return p

def add_figure_caption(doc, text):
    p = add_p(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=80, space_after=200)
    for r in p.runs:
        r.bold = True
        r.font.size = Pt(11)
    return p

def add_page_break(doc):
    doc.add_page_break()

print("Base generator framework configured.")
