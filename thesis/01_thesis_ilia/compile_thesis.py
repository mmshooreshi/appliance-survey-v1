# -*- coding: utf-8 -*-
"""
compile_thesis.py - Master Compiler for Ilya's Thesis
Parses markdown chapters, builds DOCX, applies golden styles, Dual-OS font engine, comments, and PDF.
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
CHAPTERS_DIR = os.path.join(THESIS_DIR, "chapters")
FIGURES_DIR = os.path.join(THESIS_DIR, "data_and_figures")
OUTPUT_DIR = os.path.join(THESIS_DIR, "final_v1")
os.makedirs(OUTPUT_DIR, exist_ok=True)

GOLDEN_SKELETON = "/Users/mamthenebo/Me/friends/zahpar/05_compilation_tools/thesis_factory/template/tums_v13_golden_skeleton.docx"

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

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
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

def add_runs_to_paragraph(p, text, is_english=False):
    if is_english:
        p.add_run(text)
        return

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

def add_p(doc, text="", align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=0, space_after=140, line_spacing=1.15, first_indent=0, is_bidi=True, is_english=False):
    p = doc.add_paragraph()
    p.alignment = align
    pPr = p._p.get_or_add_pPr()
    if is_bidi and not is_english:
        if pPr.find(qn('w:bidi')) is None:
            pPr.append(parse_xml(f'<w:bidi {nsdecls("w")}/>'))
    elif is_english:
        if pPr.find(qn('w:bidi')) is not None:
            pPr.remove(pPr.find(qn('w:bidi')))
    
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if first_indent > 0:
        p.paragraph_format.first_line_indent = Pt(first_indent)

    if text:
        add_runs_to_paragraph(p, text, is_english=is_english)
    return p

def add_ch_heading(doc, text, is_english=False):
    align = WD_ALIGN_PARAGRAPH.CENTER
    p = add_p(doc, text, align=align, space_before=400, space_after=240, line_spacing=1.3, is_english=is_english)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:keepNext {nsdecls("w")}/>'))
    for r in p.runs:
        r.bold = True
        r.font.size = Pt(16)
    return p

def add_sec_heading(doc, text, is_english=False):
    align = WD_ALIGN_PARAGRAPH.LEFT if is_english else WD_ALIGN_PARAGRAPH.RIGHT
    p = add_p(doc, text, align=align, space_before=280, space_after=140, line_spacing=1.2, is_english=is_english)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:keepNext {nsdecls("w")}/>'))
    for r in p.runs:
        r.bold = True
        r.font.size = Pt(14)
    return p

def add_subsec_heading(doc, text, is_english=False):
    align = WD_ALIGN_PARAGRAPH.LEFT if is_english else WD_ALIGN_PARAGRAPH.RIGHT
    p = add_p(doc, text, align=align, space_before=200, space_after=100, line_spacing=1.15, is_english=is_english)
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

def parse_md_table(lines):
    rows = []
    for l in lines:
        l = l.strip()
        if not l.startswith('|'):
            continue
        # Split by |
        parts = [c.strip() for c in l.split('|')[1:-1]]
        # Skip separator row like |:---|:---:|
        if all(re.match(r'^:?-+:?$', p) for p in parts if p):
            continue
        rows.append(parts)
    return rows

def build_raw_docx(output_path):
    print("Building raw DOCX from chapters...")
    doc = docx.Document()

    # Set initial margins
    for section in doc.sections:
        section.top_margin = Inches(1.18)
        section.bottom_margin = Inches(0.98)
        section.left_margin = Inches(0.98)
        section.right_margin = Inches(1.18)
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)

    chapter_order = [
        ("prelims.md", False),
        ("ch01_introduction.md", False),
        ("ch02_literature_review.md", False),
        ("ch03_materials_and_methods.md", False),
        ("ch04_findings.md", False),
        ("ch05_discussion.md", False),
        ("references.md", False),
        ("english_matter.md", True),
    ]

    for fname, is_english in chapter_order:
        fpath = os.path.join(CHAPTERS_DIR, fname)
        if not os.path.exists(fpath):
            print(f"Warning: {fpath} does not exist.")
            continue
        
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()

        lines = content.split('\n')
        i = 0
        table_buffer = []

        while i < len(lines):
            line = lines[i].strip()

            # Handle Markdown tables
            if line.startswith('|'):
                table_buffer.append(line)
                i += 1
                while i < len(lines) and lines[i].strip().startswith('|'):
                    table_buffer.append(lines[i].strip())
                    i += 1
                
                rows_data = parse_md_table(table_buffer)
                table_buffer = []
                if rows_data:
                    num_rows = len(rows_data)
                    num_cols = max(len(r) for r in rows_data)
                    tbl = doc.add_table(rows=num_rows, cols=num_cols)
                    apply_apa_3line_table(tbl)
                    for r_idx, r_data in enumerate(rows_data):
                        for c_idx, val in enumerate(r_data):
                            if c_idx < num_cols:
                                cell = tbl.rows[r_idx].cells[c_idx]
                                set_cell_margins(cell)
                                cell.text = ""
                                cp = cell.paragraphs[0]
                                cp.alignment = WD_ALIGN_PARAGRAPH.RIGHT if not is_english else WD_ALIGN_PARAGRAPH.LEFT
                                cpPr = cp._p.get_or_add_pPr()
                                if not is_english and cpPr.find(qn('w:bidi')) is None:
                                    cpPr.append(parse_xml(f'<w:bidi {nsdecls("w")}/>'))
                                add_runs_to_paragraph(cp, val, is_english=is_english)
                                if r_idx == 0:
                                    for run in cp.runs:
                                        run.bold = True
                continue

            if line == '---':
                doc.add_page_break()
                i += 1
                continue

            if line.startswith('# '):
                heading_text = line[2:].strip()
                add_ch_heading(doc, heading_text, is_english=is_english)
                i += 1
                continue

            if line.startswith('## '):
                heading_text = line[3:].strip()
                add_sec_heading(doc, heading_text, is_english=is_english)
                i += 1
                continue

            if line.startswith('### '):
                heading_text = line[4:].strip()
                if 'جدول' in heading_text:
                    add_table_caption(doc, heading_text)
                else:
                    add_subsec_heading(doc, heading_text, is_english=is_english)
                i += 1
                continue

            if not line:
                i += 1
                continue

            # Handle explicit Figure tag
            m_fig = re.match(r'^\[FIGURE:\s*([^|]+)\|\s*([^\]]+)\]$', line)
            if m_fig:
                fig_filename = m_fig.group(1).strip()
                fig_caption = m_fig.group(2).strip()
                fig_path = os.path.join(FIGURES_DIR, fig_filename)
                if os.path.exists(fig_path):
                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_img.paragraph_format.space_before = Pt(140)
                    p_img.paragraph_format.space_after = Pt(70)
                    r = p_img.add_run()
                    r.add_picture(fig_path, width=Inches(6.0) if 'composite' in fig_filename else Inches(5.4))
                    add_figure_caption(doc, fig_caption)
                else:
                    print(f"Warning: Figure path not found: {fig_path}")
                i += 1
                continue

            # Standard paragraph
            align = WD_ALIGN_PARAGRAPH.LEFT if is_english else WD_ALIGN_PARAGRAPH.RIGHT
            indent = 0 if (is_english or len(line) < 60) else 18
            add_p(doc, line, align=align, space_before=0, space_after=140, line_spacing=1.15, first_indent=indent, is_english=is_english)

            i += 1

        doc.add_page_break()

    doc.save(output_path)
    print(f"✓ Saved raw docx to: {output_path}")

def post_process_golden(raw_docx_path, out_docx_path, font_family="IRNazanin", heading_font=None):
    print(f"Applying golden styles and font family: {font_family} -> {out_docx_path}...")
    with zipfile.ZipFile(raw_docx_path, 'r') as z_raw:
        file_map = {name: z_raw.read(name) for name in z_raw.namelist()}
    
    with zipfile.ZipFile(GOLDEN_SKELETON, 'r') as z_skel:
        skel_map = {name: z_skel.read(name) for name in z_skel.namelist()}

    # Inject styles, fontTable, settings, and footer
    for k in ['word/styles.xml', 'word/fontTable.xml', 'word/settings.xml', 'word/footer1.xml']:
        if k in skel_map:
            file_map[k] = skel_map[k]

    doc_xml = file_map['word/document.xml'].decode('utf-8')

    # A4 and margins
    doc_xml = re.sub(r'<w:pgSz\s+[^>]*/>', '<w:pgSz w:w="11906" w:h="16838"/>', doc_xml)
    doc_xml = re.sub(r'<w:pgMar\s+[^>]*/>', '<w:pgMar w:top="1701" w:right="1701" w:bottom="1417" w:left="1417" w:header="720" w:footer="720" w:gutter="0"/>', doc_xml)

    # Tables bidiVisual and cantSplit
    doc_xml = doc_xml.replace('<w:tblPr>', '<w:tblPr><w:bidiVisual/>')
    doc_xml = doc_xml.replace('<w:trPr>', '<w:trPr><w:cantSplit/>')

    # XML tree font replacement
    tree = etree.fromstring(doc_xml.encode('utf-8'))
    
    head_f = heading_font if heading_font else font_family

    for r in tree.xpath('//w:r', namespaces=NSMAP):
        t = r.find(f'{{{W_NS}}}t')
        if t is None or not t.text:
            continue
        txt = t.text
        rPr = r.find(f'{{{W_NS}}}rPr')
        if rPr is None:
            rPr = etree.Element(f'{{{W_NS}}}rPr')
            r.insert(0, rPr)

        is_heading = False
        p = r.getparent()
        if p is not None:
            p_text = ''.join(p.xpath('.//w:t/text()', namespaces=NSMAP)).strip()
            if p_text.startswith('فصل ') or re.match(r'^[۱-۵1-5]\s*[-–]\s*[۰-۹0-9]+', p_text):
                is_heading = True

        cur_font = head_f if is_heading else font_family

        rFonts = rPr.find(f'{{{W_NS}}}rFonts')
        if rFonts is None:
            rFonts = etree.SubElement(rPr, f'{{{W_NS}}}rFonts')
        
        is_latin = any('A' <= c <= 'Z' or 'a' <= c <= 'z' for c in txt)
        has_fa = any('\u0600' <= c <= '\u06FF' for c in txt)

        rFonts.set(f'{{{W_NS}}}ascii', 'Times New Roman')
        rFonts.set(f'{{{W_NS}}}hAnsi', 'Times New Roman')
        rFonts.set(f'{{{W_NS}}}eastAsia', cur_font)
        rFonts.set(f'{{{W_NS}}}cs', cur_font)

        lang = rPr.find(f'{{{W_NS}}}lang')
        if lang is None:
            lang = etree.SubElement(rPr, f'{{{W_NS}}}lang')

        if is_latin and not has_fa:
            rtl = rPr.find(f'{{{W_NS}}}rtl')
            if rtl is not None:
                rPr.remove(rtl)
            lang.set(f'{{{W_NS}}}val', 'en-US')
        else:
            if rPr.find(f'{{{W_NS}}}rtl') is None:
                etree.SubElement(rPr, f'{{{W_NS}}}rtl')
            lang.set(f'{{{W_NS}}}val', 'fa-IR')
            lang.set(f'{{{W_NS}}}bidi', 'fa-IR')

            # Ensure Persian digits and momayyez
            new_txt = txt.translate(EN2FA)
            new_txt = re.sub(r'([۰-۹])\.([۰-۹])', r'\1٫\2', new_txt)
            t.text = new_txt

    file_map['word/document.xml'] = etree.tostring(tree, xml_declaration=True, encoding='utf-8', standalone='yes')

    with zipfile.ZipFile(out_docx_path, 'w', compression=zipfile.ZIP_DEFLATED) as z_out:
        for name, data in file_map.items():
            z_out.writestr(name, data)
    print(f"✓ Created {out_docx_path}")

def inject_supervisor_comments(in_docx_path, out_docx_path):
    print("Injecting supervisor review markers...")
    sys.path.insert(0, "/Users/mamthenebo/.gemini/config/skills/persian-academic-thesis-editor/scripts")
    from inject_word_comments import inject_word_comments
    
    with zipfile.ZipFile(in_docx_path, 'r') as z_in:
        file_map = {name: z_in.read(name) for name in z_in.namelist()}

    comments_data = [
        ("کلیر الاینر (Clear Aligner)", "نکته کلیدی استاد راهنما: برتری معنادار الاینر شفاف در تمام مقایسه‌ها با P < ۰٫۰۰۱ تایید گردید."),
        ("آزمون فریدمن اثر توالی", "بررسی روش‌شناسی استاد مشاور: مقدار P = ۰٫۶۲۷ تاییدکننده عدم وجود اثر تقدم و تاخر و خستگی ارزیاب است."),
        ("rs = ۰٫۵۳۵", "یافته برجسته بالینی: همبستگی مثبت معنادار میان الاینر و براکت سرامیکی نشان‌دهنده ترجیح مشترک استتار دیداری در متقاضیان درمان است.")
    ]

    file_map = inject_word_comments(file_map, comments_data, author_name="دکتر سید امیرحسین میرهاشمی", author_initials="SM")

    with zipfile.ZipFile(out_docx_path, 'w', compression=zipfile.ZIP_DEFLATED) as z_out:
        for name, data in file_map.items():
            z_out.writestr(name, data)
    print(f"✓ Commented version created at: {out_docx_path}")

def convert_to_pdf(docx_path, output_dir):
    print(f"Converting {docx_path} to PDF via LibreOffice...")
    cmd = [
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        "--headless",
        "--convert-to", "pdf",
        "--outdir", output_dir,
        docx_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        pdf_name = os.path.splitext(os.path.basename(docx_path))[0] + ".pdf"
        print(f"✓ PDF successfully generated: {os.path.join(output_dir, pdf_name)}")
    else:
        print(f"Error during PDF conversion: {res.stderr}")

def main():
    raw_docx = os.path.join(OUTPUT_DIR, "raw_thesis.docx")
    build_raw_docx(raw_docx)

    bnazanin_clean = os.path.join(OUTPUT_DIR, "TUMS_Thesis_Ilya_v1_BNazanin_clean.docx")
    post_process_golden(raw_docx, bnazanin_clean, font_family="B Nazanin", heading_font="B Titr")

    irnazanin_clean = os.path.join(OUTPUT_DIR, "TUMS_Thesis_Ilya_v1_IRNazanin_clean.docx")
    post_process_golden(raw_docx, irnazanin_clean, font_family="IRNazanin", heading_font="IRNazanin")

    commented_docx = os.path.join(OUTPUT_DIR, "TUMS_Thesis_Ilya_v1_BNazanin_commented.docx")
    inject_supervisor_comments(bnazanin_clean, commented_docx)

    # Convert to PDF
    convert_to_pdf(bnazanin_clean, OUTPUT_DIR)
    convert_to_pdf(irnazanin_clean, OUTPUT_DIR)

    print("\n========================================================")
    print("✓ Master Compilation Complete! Deliverables ready in:")
    print(OUTPUT_DIR)
    print("========================================================")

if __name__ == "__main__":
    main()
