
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
