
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
    new_body.append(mk_p("پایان‌نامه برای دریافت درجه دکتری عمومی دندانپزشکی (D.D.S)\nرشته: ارتودانتیکس", align="center", size=24, font=font, before=200))
    new_body.append(mk_p("عنوان:\nبررسی ادراک زیبایی افراد عادی ایرانی در زمینه استفاده از کلیر الاینر و براکت سرامیکی و فلزی در سال ۱۴۰۵", align="center", size=28, bold=True, font=heading_font, before=300))
    new_body.append(mk_p("نگارش و تدوین:\nامیرحسین عبادی\nشماره دانشجویی: ۴۰۱۱۱۲۷۲۰۴۳", align="center", size=26, bold=True, font=font, before=200))
    new_body.append(mk_p("اساتید راهنما:\nجناب آقای دکتر سید امیرحسین میرهاشمی (دانشیار و متخصص ارتودانتیکس - استاد راهنمای اول)\nسرکار خانم دکتر عاطفه صفارشاهرودی (دانشیار و متخصص ارتودانتیکس - استاد راهنمای دوم)\n\nاستاد مشاور روش‌شناسی و آمار:\nجناب آقای دکتر محمدجواد خرازی‌فرد (متخصص اپیدمیولوژی و آمار زیستی)", align="center", size=22, font=font, before=200))
    new_body.append(mk_p("سال دفاع: ۱۴۰۵\nکد طرح پژوهشیار: ۴۰۱۱۱۲۷۲۰۴۳ (کد رهگیری: ۷۰۷۶۹)", align="center", size=22, font=font, before=200))
    
    p_sec0 = mk_p()
    p_sec0.find(qn(W_NS, "pPr")).append(sect_0)
    new_body.append(p_sec0)

    # ==================== SECTION 1: Prelims + Chapter 1 ====================
    new_body.append(bismillah)
    new_body.append(mk_pb())
    new_body.append(inner_tums)
    new_body.append(mk_p("دانشگاه علوم پزشکی و خدمات بهداشتی درمانی تهران\nمعاونت پژوهشی - دانشکده دندانپزشکی\nگروه آموزشی ارتودانتیکس", align="center", size=24, bold=True, font=heading_font))
    new_body.append(mk_p("عنوان:\nبررسی ادراک زیبایی افراد عادی ایرانی در زمینه استفاده از کلیر الاینر و براکت سرامیکی و فلزی در سال ۱۴۰۵", align="center", size=28, bold=True, font=heading_font, before=200))
    new_body.append(mk_p("پایان‌نامه برای دریافت درجه دکتری عمومی دندانپزشکی (D.D.S)\nرشته: ارتودانتیکس", align="center", size=24, font=font, before=200))
    new_body.append(mk_p("نگارنده: امیرحسین عبادی\nشماره دانشجویی: ۴۰۱۱۱۲۷۲۰۴۳\n\nاساتید راهنما:\nدکتر سید امیرحسین میرهاشمی (دانشیار و متخصص ارتودانتیکس - استاد راهنمای اول)\nدکتر عاطفه صفارشاهرودی (دانشیار و متخصص ارتودانتیکس - استاد راهنمای دوم)\n\nاستاد مشاور روش‌شناسی و آمار:\nدکتر محمدجواد خرازی‌فرد (متخصص اپیدمیولوژی و آمار زیستی)", align="center", size=22, font=font, before=200))
    new_body.append(mk_p("سال تحصیلی: ۱۴۰۵ - ۱۴۰۴\nکد طرح پژوهشیار: ۴۰۱۱۱۲۷۲۰۴۳ | کد رهگیری: ۷۰۷۶۹", align="center", size=22, font=font, before=160))
    new_body.append(mk_pb())

    # Declaration
    new_body.append(mk_heading(1, "اظهارنامه دانشجو و تعهدنامه اخلاق پژوهش", font=font, heading_font=heading_font))
    new_body.append(mk_p("موضوع پایان‌نامه: بررسی ادراک زیبایی افراد عادی ایرانی در زمینه استفاده از کلیر الاینر و براکت سرامیکی و فلزی در سال ۱۴۰۵", bold=True, font=font, before=140))
    new_body.append(mk_p("اینجانب امیرحسین عبادی دانشجوی دوره دکتری عمومی دندانپزشکی ورودی سال ۱۴۰۱ دانشکده دندانپزشکی دانشگاه علوم پزشکی تهران، با شماره دانشجویی ۴۰۱۱۱۲۷۲۰۴۳، بدین‌وسیله متعهد می‌شوم که کلیه اطلاعات و مطالب ارائه‌شده در این پایان‌نامه حاصل پژوهش اصیل اینجانب تحت راهنمایی اساتید محترم راهنما بوده و از هرگونه سرقت علمی، داده‌سازی، و تحریف پرهیز کامل به عمل آمده است.", font=font, before=100))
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
    new_body.append(mk_heading(1, "تقدیم", font=font, heading_font=heading_font))
    new_body.append(mk_p("تقدیم به پدر و مادر مهربانم، که مهر بی‌دریغ، دعای خیر و ایثار بی‌پایان‌شان بزرگترین سرمایه زندگی و پشتیبان همیشگی من در تمامی لحظات تحصیل بوده است.", align="center", size=26, font=font, before=400))
    new_body.append(mk_pb())
    new_body.append(mk_heading(1, "سپاسگزاری", font=font, heading_font=heading_font))
    new_body.append(mk_p("بر خود واجب می‌دانم مراتب امتنان و سپاسگزاری قلبی خود را به پیشگاه اساتید ارجمندم تقدیم نمایم:\n- جناب آقای دکتر سید امیرحسین میرهاشمی، مجری اصلی پژوهش و استاد راهنمای اول، که با درایت، بزرگواری و هدایت‌های عالمانه چراغ راه من در اجرای این رساله بودند.\n- سرکار خانم دکتر عاطفه صفارشاهرودی، استاد راهنمای دوم، که با همراهی صمیمانه، دقت‌نظر علمی و پیگیری‌های بی‌دریغ مایه دلگرمی بودند.\n- جناب آقای دکتر محمدجواد خرازی‌فرد، استاد مشاور متدولوژی و آمار، که با دانش سرشار در اپیدمیولوژی و تحلیل داده‌ها، این مطالعه را به استانداردهای بالای پژوهشی رساندند.\n- همچنین از داوطلبان گرامی که با مشارکت صمیمانه خود اجرای این پژوهش را ممکن ساختند، صمیمانه سپاسگزارم.", font=font, before=160))
    new_body.append(mk_pb())

    # Persian Abstract
    prelims_blocks = parse_md(os.path.join(CHAP_DIR, "prelims.md"))
    new_body.append(mk_heading(1, "چکیده", font=font, heading_font=heading_font))
    new_body.append(mk_p("بررسی ادراک زیبایی افراد عادی ایرانی در زمینه استفاده از کلیر الاینر و براکت سرامیکی و فلزی در سال ۱۴۰۵", align="center", size=24, bold=True, font=heading_font, before=100, after=200))
    
    # Extract abstract paragraphs from prelims
    in_abs = False
    for b in prelims_blocks:
        if b[0] == "h2" and "چکیده" in b[1]:
            in_abs = True
            continue
        if in_abs:
            if b[0] in ("h2", "page_break"): break
            if b[0] == "p" and not b[1].startswith("**عنوان"):
                new_body.append(mk_p(b[1], font=font, before=80, after=80, line=260))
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
        new_body.append(mk_toc(txt, pg, level=1, font=font))
    new_body.append(mk_pb())

    # List of Figures
    new_body.append(mk_heading(1, "فهرست شکل‌ها", font=font, heading_font=heading_font))
    for txt, pg in FIGURES_TOC:
        new_body.append(mk_toc(txt, pg, level=1, font=font))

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
    new_body.append(mk_table(TABLE_1_1, widths=[1600, 1000, 1100, 2924, 1300, 1300], font=font, heading_font=heading_font))

    # End Section 1
    p_sec1 = mk_p()
    p_sec1.find(qn(W_NS, "pPr")).append(sect_1)
    new_body.append(p_sec1)

    # ==================== SECTION 2: Chapter 2 Divider ====================
    p_d2_1, p_d2_2 = mk_divider_paras("فصل دوم", "بررسی متون", heading_font=heading_font)
    new_body.append(p_d2_1)
    new_body.append(p_d2_2)
    p_sec2 = mk_p()
    p_sec2.find(qn(W_NS, "pPr")).append(sect_2)
    new_body.append(p_sec2)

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
    p_sec3 = mk_p()
    p_sec3.find(qn(W_NS, "pPr")).append(sect_3)
    new_body.append(p_sec3)

    # ==================== SECTION 4: Chapter 3 Divider ====================
    p_d3_1, p_d3_2 = mk_divider_paras("فصل سوم", "مواد و روش‌ها", heading_font=heading_font)
    new_body.append(p_d3_1)
    new_body.append(p_d3_2)
    p_sec4 = mk_p()
    p_sec4.find(qn(W_NS, "pPr")).append(sect_4)
    new_body.append(p_sec4)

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
    p_sec5 = mk_p()
    p_sec5.find(qn(W_NS, "pPr")).append(sect_5)
    new_body.append(p_sec5)

    # ==================== SECTION 6: Chapter 4 Divider ====================
    p_d4_1, p_d4_2 = mk_divider_paras("فصل چهارم", "یافته‌ها و نتایج پژوهش", heading_font=heading_font)
    new_body.append(p_d4_1)
    new_body.append(p_d4_2)
    p_sec6 = mk_p()
    p_sec6.find(qn(W_NS, "pPr")).append(sect_6)
    new_body.append(p_sec6)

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
            if nc == 4: tw = [2400, 2600, 2100, 2124]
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
            new_body.append(mk_p(b[1], font=font, indent=400, before=60, after=120))
        elif b[0] == "page_break":
            new_body.append(mk_pb())

    # Chapter 5 divider page
    p_d5_1, p_d5_2 = mk_divider_paras("فصل پنجم", "بحث و نتیجه‌گیری", heading_font=heading_font, page_break_before=True)
    new_body.append(p_d5_1)
    new_body.append(p_d5_2)
    p_sec7 = mk_p()
    p_sec7.find(qn(W_NS, "pPr")).append(sect_7)
    new_body.append(p_sec7)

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
            p_ref = mk_p(b[1], align="left", is_en=True, size=22, before=40, after=80, line=240)
            p_ref.find(qn(W_NS, "pPr")).append(mk_sub(mk_el(qn(W_NS, "ind")), qn(W_NS, "hanging"), {"w": "360"}))
            new_body.append(p_ref)

    p_sec8 = mk_p()
    p_sec8.find(qn(W_NS, "pPr")).append(sect_8)
    new_body.append(p_sec8)

    # ==================== SECTION 9: English Matter ====================
    en_blocks = parse_md(os.path.join(CHAP_DIR, "english_matter.md"))
    new_body.append(mk_heading(1, "Declaration of Originality", is_en=True, heading_font="Times New Roman", font="Times New Roman"))
    new_body.append(mk_p("Hereby I declare that the present thesis entitled \"Iranian Laypeople's Esthetic Perception of Clear Aligners, Ceramic Brackets and Metal Brackets in 2026\" is the result of my own independent research conducted at the Department of Orthodontics, School of Dentistry, Tehran University of Medical Sciences.", is_en=True, size=24, before=140, font="Times New Roman"))
    new_body.append(mk_p("I also declare that no part of this thesis has been submitted for any other degree or diploma at any other university or institution, and that all sources and literature utilized herein have been fully cited according to standard scientific ethics.", is_en=True, size=24, before=100, font="Times New Roman"))
    new_body.append(mk_p("Student: Amirhossein Ebadi                                    Signature: ........................................", is_en=True, size=24, before=300, font="Times New Roman"))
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
    new_body.append(mk_p("By:\nAmirhossein Ebadi\nStudent ID: 40111272043\n\nSupervisors:\nDr. Seyed Amirhossein Mirhashemi (Associate Professor of Orthodontics - First Supervisor)\nDr. Atefeh Saffar Shahroudi (Associate Professor of Orthodontics - Second Supervisor)\n\nMethodology & Biostatistics Consultant:\nDr. Mohammad Javad Kharazifard (Epidemiologist & Biostatistician)", align="center", is_en=True, size=22, font="Times New Roman", before=200))
    new_body.append(mk_p("Academic Year: 2025 – 2026\nProposal Code: 40111272043 | Tracking Code: 70769", align="center", is_en=True, size=20, font="Times New Roman", before=160))
    new_body.append(mk_pb())

    # English Outer Cover
    new_body.append(en_outer_logo)
    new_body.append(mk_p("Tehran University of Medical Sciences\nSchool of Dentistry\nDepartment of Orthodontics", align="center", is_en=True, size=24, bold=True, font="Times New Roman"))
    new_body.append(mk_p("Title:\nIranian Laypeople's Esthetic Perception of Clear Aligners, Ceramic Brackets and Metal Brackets in 2026", align="center", is_en=True, size=28, bold=True, font="Times New Roman", before=260))
    new_body.append(mk_p("A Thesis Submitted in Partial Fulfillment of the Requirements for the Degree of\nDoctor of Dental Surgery (D.D.S.)", align="center", is_en=True, size=22, font="Times New Roman", before=200))
    new_body.append(mk_p("By:\nAmirhossein Ebadi\n\nSupervisors:\nDr. Seyed Amirhossein Mirhashemi\nDr. Atefeh Saffar Shahroudi\n\nConsultant:\nDr. Mohammad Javad Kharazifard", align="center", is_en=True, size=22, font="Times New Roman", before=200))
    new_body.append(mk_p("Academic Year: 2025 – 2026", align="center", is_en=True, size=22, font="Times New Roman", before=200))

    new_body.append(sect_9)
    return new_body

print("assemble_body function defined.")
