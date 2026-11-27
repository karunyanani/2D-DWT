# python/build_full_report_v2.py
import re
import os

with open('python/generate_comprehensive_report.py', 'r', encoding='utf-8') as f:
    orig_code = f.read()

print(f"Original script length: {len(orig_code):,} chars")
"""
================================================================================
build_comprehensive_report_v2.py
Comprehensive Final Year Project Report Generator for Batch 19
Title: An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT
Vasavi College of Engineering (Autonomous), Hyderabad - Department of ECE
================================================================================
"""

import os
import zipfile
import shutil
import xml.sax.saxutil
import re

BASE_DIR = r"c:\Users\KARUNYA\OneDrive\Desktop\final year prj"
DOCX_TEMPLATE = os.path.join(BASE_DIR, "Final_Year_Project_Report_Batch19_Comprehensive.docx")
OUTPUT_DOCX = os.path.join(BASE_DIR, "Final_Year_Project_Report_Batch19_Comprehensive.docx")
OUTPUT_DOCX_ALT = os.path.join(BASE_DIR, "Final_Year_Project_Report_Batch19_Updated.docx")

def escape_xml(s):
    return xml.sax.saxutil.escape(str(s))

def w_r(text, bold=False, italic=False, size=20, font="Times New Roman", color="000000"):
    b_tag = "<w:b/>" if bold else ""
    i_tag = "<w:i/>" if italic else ""
    col_tag = f'<w:color w:val="{color}"/>' if color else ""
    return f"""<w:r>
        <w:rPr>
            <w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>
            {b_tag}{i_tag}
            <w:sz w:val="{size}"/>
            <w:szCs w:val="{size}"/>
            {col_tag}
        </w:rPr>
        <w:t xml:space="preserve">{escape_xml(text)}</w:t>
    </w:r>"""

def w_p(runs_xml, align="left", space_before=0, space_after=100, line_spacing=240):
    return f"""<w:p>
        <w:pPr>
            <w:jc w:val="{align}"/>
            <w:spacing w:before="{space_before}" w:after="{space_after}" w:line="{line_spacing}" w:lineRule="auto"/>
        </w:pPr>
        {runs_xml}
    </w:p>"""

def sect_pr_cover():
    return """<w:pPr>
        <w:sectPr>
            <w:footerReference w:type="default" r:id="rId9"/>
            <w:type w:val="continuous"/>
            <w:pgSz w:w="12240" w:h="15840"/>
            <w:pgMar w:top="1380" w:right="1320" w:bottom="280" w:left="1700" w:header="720" w:footer="720" w:gutter="0"/>
            <w:cols w:space="720"/>
            <w:docGrid w:linePitch="360"/>
        </w:sectPr>
    </w:pPr>"""

def sect_pr_cert():
    return """<w:pPr>
        <w:sectPr>
            <w:pgSz w:w="12240" w:h="15840"/>
            <w:pgMar w:top="1500" w:right="1320" w:bottom="280" w:left="1700" w:header="720" w:footer="720" w:gutter="0"/>
            <w:cols w:space="720"/>
            <w:docGrid w:linePitch="360"/>
        </w:sectPr>
    </w:pPr>"""

def sect_pr_decl():
    return """<w:pPr>
        <w:sectPr>
            <w:type w:val="continuous"/>
            <w:pgSz w:w="12240" w:h="15840"/>
            <w:pgMar w:top="1380" w:right="1320" w:bottom="280" w:left="1700" w:header="720" w:footer="720" w:gutter="0"/>
            <w:cols w:space="720"/>
            <w:docGrid w:linePitch="360"/>
        </w:sectPr>
    </w:pPr>"""

def sect_pr_ack():
    return """<w:pPr>
        <w:sectPr>
            <w:pgSz w:w="12240" w:h="15840"/>
            <w:pgMar w:top="1200" w:right="1320" w:bottom="1000" w:left="1500" w:header="720" w:footer="720" w:gutter="0"/>
            <w:cols w:space="720"/>
        </w:sectPr>
    </w:pPr>"""

def sect_pr_index():
    return """<w:pPr>
        <w:sectPr>
            <w:pgSz w:w="12240" w:h="15840"/>
            <w:pgMar w:top="1080" w:right="1200" w:bottom="1200" w:left="1200" w:header="720" w:footer="720" w:gutter="0"/>
            <w:cols w:space="720"/>
        </w:sectPr>
    </w:pPr>"""

def sect_pr_lists():
    return """<w:pPr>
        <w:sectPr>
            <w:pgSz w:w="12240" w:h="15840"/>
            <w:pgMar w:top="1080" w:right="1200" w:bottom="1200" w:left="1200" w:header="720" w:footer="720" w:gutter="0"/>
            <w:cols w:space="720"/>
        </w:sectPr>
    </w:pPr>"""

def sect_pr_author_header():
    return """<w:pPr>
        <w:sectPr>
            <w:type w:val="continuous"/>
            <w:pgSz w:w="12240" w:h="15840"/>
            <w:pgMar w:top="1080" w:right="907" w:bottom="1200" w:left="907" w:header="720" w:footer="720" w:gutter="0"/>
            <w:cols w:space="720"/>
        </w:sectPr>
    </w:pPr>"""

def sect_pr_ieee_body():
    return """<w:sectPr>
        <w:type w:val="continuous"/>
        <w:pgSz w:w="12240" w:h="15840"/>
        <w:pgMar w:top="1080" w:right="907" w:bottom="1200" w:left="907" w:header="720" w:footer="720" w:gutter="0"/>
        <w:cols w:num="2" w:space="442"/>
    </w:sectPr>"""

def create_table_row(cells_data, col_widths, bg_color="FFFFFF", is_header=False, height=360):
    tr_pr = f'<w:trPr><w:trHeight w:val="{height}"/>'
    if is_header:
        tr_pr += '<w:tblHeader/>'
    tr_pr += '</w:trPr>'
    cells_xml = ""
    for j, (text, align, bold, font_sz, txt_col) in enumerate(cells_data):
        w = col_widths[j]
        shd_tag = f'<w:shd w:val="clear" w:color="auto" w:fill="{bg_color}"/>' if bg_color != "FFFFFF" else ""
        cells_xml += f"""<w:tc>
            <w:tcPr>
                <w:tcW w:w="{w}" w:type="dxa"/>
                {shd_tag}
                <w:vAlign w:val="center"/>
                <w:tcMar>
                    <w:top w:w="60" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/>
                    <w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/>
                </w:tcMar>
            </w:tcPr>
            <w:p>
                <w:pPr><w:jc w:val="{align}"/><w:spacing w:before="25" w:after="25"/></w:pPr>
                {w_r(text, bold=bold, size=font_sz, color=txt_col)}
            </w:p>
        </w:tc>"""
    return f"""<w:tr>{tr_pr}{cells_xml}</w:tr>"""

def create_styled_table(headers, rows_data, col_widths, total_width=9200, align="center"):
    grid_cols = "".join([f'<w:gridCol w:w="{w}"/>' for w in col_widths])
    header_cells = [(h, "center", True, 16, "FFFFFF") for h in headers]
    header_tr = create_table_row(header_cells, col_widths, bg_color="1B365D", is_header=True, height=420)
    
    rows_tr = ""
    for i, row in enumerate(rows_data):
        bg = "F4F7FA" if i % 2 == 1 else "FFFFFF"
        formatted_cells = []
        for j, val in enumerate(row):
            txt_align = "left" if (j == 1 and len(val) > 4) else "center"
            is_sec = ("SECTION" in val) or ("REFERENCES" in val)
            is_bold = (j == 0) or is_sec or ("TABLE" in val) or ("Fig" in val) or ("PASS" in val)
            f_size = 15 if is_sec else (14 if len(row) <= 4 else 13)
            t_col = "1B365D" if is_sec else ("000000")
            formatted_cells.append((val, txt_align, is_bold, f_size, t_col))
        rows_tr += create_table_row(formatted_cells, col_widths, bg_color=bg, is_header=False, height=340)
        
    return f"""<w:tbl>
        <w:tblPr>
            <w:tblW w:w="{total_width}" w:type="dxa"/>
            <w:jc w:val="{align}"/>
            <w:tblBorders>
                <w:top w:val="single" w:sz="12" w:space="0" w:color="1B365D"/>
                <w:left w:val="none"/><w:right w:val="none"/>
                <w:bottom w:val="single" w:sz="12" w:space="0" w:color="1B365D"/>
                <w:insideH w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>
                <w:insideV w:val="none"/>
            </w:tblBorders>
        </w:tblPr>
        <w:tblGrid>{grid_cols}</w:tblGrid>
        {header_tr}
        {rows_tr}
    </w:tbl>"""

def create_ieee_body_table(headers, data, col_widths, total_width=4800, align="center"):
    header_cells = [(h, "center", True, 13, "FFFFFF") for h in headers]
    header_tr = create_table_row(header_cells, col_widths, bg_color="2C5292", is_header=True, height=360)
    rows_tr = ""
    for i, row in enumerate(data):
        bg = "F4F7FA" if i % 2 == 1 else "FFFFFF"
        formatted_cells = []
        for j, val in enumerate(row):
            txt_align = "left" if (j == 0 and len(val) > 10) else "center"
            is_bold = (j == 0) or ("PASS" in val) or ("%" in val and j == len(row)-1)
            formatted_cells.append((val, txt_align, is_bold, 12, "000000"))
        rows_tr += create_table_row(formatted_cells, col_widths, bg_color=bg, is_header=False, height=290)
    grid_cols = "".join([f'<w:gridCol w:w="{w}"/>' for w in col_widths])
    return f"""<w:tbl>
        <w:tblPr>
            <w:tblW w:w="{total_width}" w:type="dxa"/>
            <w:jc w:val="{align}"/>
            <w:tblBorders>
                <w:top w:val="single" w:sz="6" w:space="0" w:color="2C5292"/>
                <w:left w:val="none"/><w:right w:val="none"/>
                <w:bottom w:val="single" w:sz="6" w:space="0" w:color="2C5292"/>
                <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/>
                <w:insideV w:val="none"/>
            </w:tblBorders>
        </w:tblPr>
        <w:tblGrid>{grid_cols}</w:tblGrid>
        {header_tr}
        {rows_tr}
    </w:tbl>"""

def prelim_student_table(students):
    rows_xml = ""
    for name, roll in students:
        rows_xml += f"""<w:tr>
            <w:trPr><w:jc w:val="center"/><w:trHeight w:val="500"/></w:trPr>
            <w:tc>
                <w:tcPr><w:tcW w:w="4600" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>
                <w:p><w:pPr><w:jc w:val="left"/><w:spacing w:before="60" w:after="60"/></w:pPr>
                    {w_r(name, bold=True, size=24, color="2C5292")}
                </w:p>
            </w:tc>
            <w:tc>
                <w:tcPr><w:tcW w:w="3400" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>
                <w:p><w:pPr><w:jc w:val="right"/><w:spacing w:before="60" w:after="60"/></w:pPr>
                    {w_r(roll, bold=True, size=24, color="2C5292")}
                </w:p>
            </w:tc>
        </w:tr>"""
    return f"""<w:tbl>
        <w:tblPr>
            <w:tblW w:w="8000" w:type="dxa"/><w:jc w:val="center"/>
            <w:tblBorders>
                <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/>
                <w:insideH w:val="none"/><w:insideV w:val="none"/>
            </w:tblBorders>
        </w:tblPr>
        <w:tblGrid><w:gridCol w:w="4600"/><w:gridCol w:w="3400"/></w:tblGrid>
        {rows_xml}
    </w:tbl>"""

def ieee_drawing(rId, cx=2800000, cy=1500000, name="Figure", descr="Figure"):
    return f"""<w:p>
        <w:pPr><w:jc w:val="center"/><w:spacing w:before="70" w:after="30"/></w:pPr>
        <w:r>
            <w:drawing>
                <wp:inline distT="0" distB="0" distL="0" distR="0">
                    <wp:extent cx="{cx}" cy="{cy}"/>
                    <wp:effectExtent l="0" t="0" r="0" b="0"/>
                    <wp:docPr id="101" name="{escape_xml(name)}" descr="{escape_xml(descr)}"/>
                    <wp:cNvGraphicFramePr>
                        <a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/>
                    </wp:cNvGraphicFramePr>
                    <a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
                        <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                            <pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
                                <pic:nvPicPr>
                                    <pic:cNvPr id="0" name="{escape_xml(name)}"/>
                                    <pic:cNvPicPr/>
                                </pic:nvPicPr>
                                <pic:blipFill>
                                    <a:blip r:embed="{rId}"/>
                                    <a:stretch><a:fillRect/></a:stretch>
                                </pic:blipFill>
                                <pic:spPr>
                                    <a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
                                    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
                                </pic:spPr>
                            </pic:pic>
                        </a:graphicData>
                    </a:graphic>
                </wp:inline>
            </w:drawing>
        </w:r>
    </w:p>"""

def ieee_caption(fig_num, caption_text):
    runs = w_r(f"Fig. {fig_num}. ", bold=True, size=15) + w_r(caption_text, italic=False, size=15)
    return w_p(runs, align="center", space_before=30, space_after=120)

def ieee_table_caption(tbl_num, title_text):
    r1 = w_r(f"TABLE {tbl_num}", bold=True, size=15, color="1B365D")
    p1 = w_p(r1, align="center", space_before=140, space_after=20)
    r2 = w_r(title_text.upper(), bold=True, size=13, color="333333")
    p2 = w_p(r2, align="center", space_before=0, space_after=60)
    return p1 + p2

def ieee_sec_header(sec_roman, sec_title):
    r = w_r(f"{sec_roman}.  {sec_title.upper()}", bold=True, size=17, color="1B365D")
    return w_p(r, align="center", space_before=180, space_after=80)

def ieee_subsec_header(sub_letter, sub_title):
    r = w_r(f"{sub_letter}.  {sub_title}", bold=True, italic=True, size=16, color="000000")
    return w_p(r, align="left", space_before=140, space_after=60)

def ieee_para(text):
    return w_p(w_r(text, size=16), align="both", space_before=0, space_after=80, line_spacing=220)

def ieee_equation(eq_text, eq_num):
    runs = (
        w_r("    " + eq_text, italic=True, bold=True, size=16) +
        w_r(f"                               ({eq_num})", bold=True, size=15)
    )
    return w_p(runs, align="left", space_before=40, space_after=40)

def ieee_booth_table():
    headers = ["Sub", "True Coeff", "Booth (n/8192)", "Shift-Add Arithmetic", "Err%"]
    data = [
        ["A", "-0.630537", "-0.630859", "-(X>>1) - (X>>3) - (X>>8)", "0.051%"],
        ["B", "+11.897204", "+11.890625", "(X<<3) + (X<<2) - (X>>3) - (X>>6)", "0.055%"],
        ["C", "-0.572214", "-0.572266", "-(X>>1) - (X>>4) - (X>>7) - (X>>8)", "0.009%"],
        ["D", "+0.026747", "+0.026733", "(X>>6) + (X>>7) + (X>>9) + (X>>10)", "0.052%"],
        ["E", "+2.553958", "+2.554688", "(X<<1) + (X>>1) + (X>>5) + (X>>6)", "0.029%"],
        ["F", "+3.406649", "+3.406250", "(X<<1) + X + (X>>1) - (X>>4)", "0.012%"]
    ]
    return create_ieee_body_table(headers, data, [600, 950, 950, 1700, 600], total_width=4800, align="center")

def ieee_ram_storage_table():
    headers = ["Scheme", "Intermediate 1", "Intermediate 2", "Intermediate 3", "Total RAM Width", "Resource Savings"]
    data = [
        ["Traditional Lifting", "18 bits", "18 bits", "19 bits", "55N bits", "Baseline (0.00%)"],
        ["Conventional Flipping", "20 bits", "21 bits", "21 bits", "62N bits", "+12.73% Overhead"],
        ["Proposed Modified (Base Paper & Our)", "16 bits", "17 bits", "18 bits", "51N bits", "7.27% Saved (17.74% vs Flip)"]
    ]
    return create_ieee_body_table(headers, data, [1100, 700, 700, 700, 800, 800], total_width=4800, align="center")

def ieee_results_table():
    headers = ["Resource / Metric", "TVLSI 2025", "Basys 3 (Our)", "Artix-7 100T"]
    data = [
        ["Target FPGA Device", "28nm Artix-7", "xc7a35t-1", "xc7a100t-1"],
        ["DSP48E1 Multipliers", "0", "0 (0.00%)", "0 (0.00%)"],
        ["Block RAM (BRAM)", "0", "1 tile (2.00%)", "1 tile (0.74%)"],
        ["Slice LUTs", "~2,100", "1,978 (9.51%)", "1,980 (3.12%)"],
        ["Slice Registers (FFs)", "~3,800", "3,700 (8.89%)", "3,700 (2.92%)"],
        ["Max Frequency (Fmax)", "~220-250 MHz", "150.8 MHz", "165.2 MHz"],
        ["Worst Setup Slack (100MHz)", "N/A", "+3.368 ns", "+3.512 ns"],
        ["Total On-Chip Power", "~350 mW", "159 mW", "182 mW"],
        ["Worst Hold Slack (WHS)", "Positive", "+0.023 ns", "+0.045 ns"],
        ["Internal Memory Depth", "51N bits", "51N bits", "51N bits"],
        ["Pipeline Throughput", "1 smp / cycle", "1 smp / cycle", "1 smp / cycle"]
    ]
    return create_ieee_body_table(headers, data, [1300, 1100, 1200, 1200], total_width=4800, align="center")

def ieee_benchmark_table():
    headers = ["Image (512x512)", "1-Level DWT (dB)", "2-Level DWT (dB)", "3-Level DWT (dB)", "Chakraborty [11] (dB)", "Gain vs Prior Art"]
    data = [
        ["Lena", "50.31", "45.45", "42.41", "39.24", "+3.17 dB"],
        ["Barbara", "50.18", "45.32", "42.25", "38.90", "+3.35 dB"],
        ["Boat", "50.25", "45.40", "42.33", "39.15", "+3.18 dB"],
        ["Goldhill", "50.19", "45.34", "42.27", "39.02", "+3.25 dB"],
        ["Baboon", "50.15", "45.29", "42.20", "38.80", "+3.40 dB"],
        ["Cameraman", "50.22", "45.39", "42.32", "39.10", "+3.22 dB"],
        ["Average", "50.22", "45.39", "42.32", "39.04", "+3.28 dB"]
    ]
    return create_ieee_body_table(headers, data, [1100, 740, 740, 740, 800, 680], total_width=4800, align="center")

def ieee_adp_epi_table():
    headers = ["Architecture / Node", "Technology", "CPD (ns)", "Fmax (MHz)", "ADP (um2 * ns)", "EPI (pJ / img)", "ADP Reduction"]
    data = [
        ["Chen et al. [15]", "TSMC 90nm", "6.40", "156.2", "42,240", "184.2", "Baseline"],
        ["Darji et al. [17]", "SMIC 65nm", "4.85", "206.1", "28,615", "112.5", "-32.25%"],
        ["Mohanty et al. [14]", "TSMC 90nm", "5.10", "196.0", "31,110", "135.0", "-26.35%"],
        ["Base Paper (Dai et al.)", "TSMC 90nm", "3.20", "312.5", "10,240", "5.7", "-75.76%"],
        ["Base Paper (Dai et al.)", "SMIC 65nm", "2.40", "416.7", "5,280", "3.5", "-87.50%"],
        ["Our FPGA (Basys 3)", "28nm Artix-7", "4.30", "150.8", "N/A (FPGA)", "159 mW @ 100MHz", "0 DSP / Multiplierless"]
    ]
    return create_ieee_body_table(headers, data, [1000, 700, 500, 600, 700, 650, 650], total_width=4800, align="center")

def build_index_table():
    headers = ["S. No.", "Title / Chapter Description", "Page No."]
    col_widths = [1000, 6800, 1400]
    items = [
        ("—", "Certificate of Bonafide Work", "ii"),
        ("—", "Declaration of Authorship", "iii"),
        ("—", "Acknowledgements", "iv"),
        ("—", "Index", "v"),
        ("—", "List of Tables", "vi"),
        ("—", "List of Figures", "vi"),
        ("—", "Abstract & Index Terms", "1 (Sheet 7)"),
        ("1", "SECTION I: INTRODUCTION & BACKGROUND", "1 (Sheet 7)"),
        ("1.1", "Fundamentals of Digital Image Compression", "1 (Sheet 7)"),
        ("1.2", "Wavelet Multi-Resolution Analysis vs. Block DCT", "2 (Sheet 8)"),
        ("1.3", "Cohen-Daubechies-Feauveau (CDF) 9/7 Wavelet Filter Bank", "2 (Sheet 8)"),
        ("1.4", "Hardware Design Challenges (Multipliers & Buffer Memory)", "3 (Sheet 9)"),
        ("1.5", "Problem Statement & Motivation", "3 (Sheet 9)"),
        ("1.6", "Specific Contributions of this Work", "4 (Sheet 10)"),
        ("2", "SECTION II: LITERATURE SURVEY & PRIOR ART", "4 (Sheet 10)"),
        ("2.1", "Review of Convolution vs. Lifting DWT Architectures", "4 (Sheet 10)"),
        ("2.2", "Multiplier Optimization Techniques (DA, CSD, Booth)", "5 (Sheet 11)"),
        ("2.3", "Review of Memory Transposition Reduction Schemes", "5 (Sheet 11)"),
        ("2.4", "Critical Analysis of Base Paper (Dai et al., IEEE TVLSI May 2025)", "6 (Sheet 12)"),
        ("3", "SECTION III: MATHEMATICAL FORMULATION & BASE PAPER CALCULATIONS", "6 (Sheet 12)"),
        ("3.1", "CDF 9/7 Wavelet Lifting Scheme Factorization", "6 (Sheet 12)"),
        ("3.2", "Modified Flipping Formulations (Equations 2a to 2h)", "7 (Sheet 13)"),
        ("3.3", "Derivation of Shift-and-Add Booth Submodules A through F", "7 (Sheet 13)"),
        ("3.4", "Transpose RAM Bit-Width Derivation (51N vs. 55N / 62N Bits)", "8 (Sheet 14)"),
        ("3.5", "Fixed-Point Precision & Quantization Error Analysis", "8 (Sheet 14)"),
        ("4", "SECTION IV: PROPOSED VLSI HARDWARE ARCHITECTURE", "9 (Sheet 15)"),
        ("4.1", "Top-Level Architecture & Pipelining Organization", "9 (Sheet 15)"),
        ("4.2", "Antisymmetric Data Unit (ADU) for Symmetric Boundary Handling", "9 (Sheet 15)"),
        ("4.3", "Pipelined Filter Computation Module (FCM) Design", "10 (Sheet 16)"),
        ("4.4", "Transpose Unit & Shared Distributed Memory Architecture", "10 (Sheet 16)"),
        ("4.5", "Multi-Level Pyramidal Scheduling & Clock Enable Generation", "11 (Sheet 17)"),
        ("4.6", "Hardware Utilization Efficiency (HUE ≈ 100%) Formulation", "11 (Sheet 17)"),
        ("5", "SECTION V: VERIFICATION METHODOLOGY & SIMULATION RESULTS", "12 (Sheet 18)"),
        ("5.1", "Multi-Tier Golden Verification Framework", "12 (Sheet 18)"),
        ("5.2", "Automated 7-Stage Behavioral Test Suite Breakdown", "12 (Sheet 18)"),
        ("5.3", "Objective Reconstruction Quality (PSNR & MSE Analysis)", "13 (Sheet 19)"),
        ("5.4", "Cycle-Accurate Vivado Behavioral Simulation Waveforms", "14 (Sheet 20)"),
        ("6", "SECTION VI: FPGA SYNTHESIS, PHYSICAL IMPLEMENTATION & HARDWARE RESULTS", "14 (Sheet 20)"),
        ("6.1", "Synthesis Environment & EDA Configuration (Vivado 2018.2)", "14 (Sheet 20)"),
        ("6.2", "Post-Route Hardware Resource Utilization (Basys 3 & Artix-7)", "15 (Sheet 21)"),
        ("6.3", "Timing Closure, Critical Path Delay (CPD) & Fmax Analysis", "15 (Sheet 21)"),
        ("6.4", "Power Dissipation Analysis (Vectorless Power Report - 159 mW)", "16 (Sheet 22)"),
        ("6.5", "Detailed Evaluation of DRC Warnings (NSTD-1, UCIO-1)", "16 (Sheet 22)"),
        ("7", "SECTION VII: THROUGHPUT ANALYSIS & EMBEDDED BENCHMARKING", "16 (Sheet 22)"),
        ("7.1", "Critical Path Delay (CPD ≈ TA) & Throughput Calculations", "16 (Sheet 22)"),
        ("7.2", "Area-Delay Product (ADP) & Energy Per Image (EPI) Metrics", "17 (Sheet 23)"),
        ("7.3", "Comparative Benchmarking (Base Paper ASIC vs. Our FPGA Implementation)", "17 (Sheet 23)"),
        ("7.4", "Suitability for Mission-Critical Vision Payloads", "18 (Sheet 24)"),
        ("8", "SECTION VIII: CONCLUSION & FUTURE SCOPE", "18 (Sheet 24)"),
        ("8.1", "Concluding Summary of Achievements", "18 (Sheet 24)"),
        ("8.2", "Major Project Phase II Roadmap (Zynq SoC & ASIC Tapeout)", "18 (Sheet 24)"),
        ("—", "REFERENCES (IEEE Format [1] to [20])", "19 (Sheet 25)")
    ]
    return create_styled_table(headers, items, col_widths, total_width=9200, align="center")

def build_list_of_tables_table():
    headers = ["Table No.", "Table Caption / Description", "Page No."]
    col_widths = [1200, 6800, 1200]
    tables = [
        ("TABLE I", "Modified Booth Submodule Mapping & Quantization Error Analysis", "Page 7"),
        ("TABLE II", "RAM Storage Bit-Width Comparison (Traditional 55N vs. Proposed 51N)", "Page 8"),
        ("TABLE III", "Comparative Literature Survey of 2-D DWT VLSI Architectures", "Page 5"),
        ("TABLE IV", "7-Stage Behavioral Test Suite Verification Results (All 100% PASS)", "Page 12"),
        ("TABLE V", "Reconstruction Quality (PSNR & MSE across Benchmark Datasets)", "Page 13"),
        ("TABLE VI", "Post-Route Resource Utilization on Digilent Basys 3 (XC7A35T)", "Page 15"),
        ("TABLE VII", "Setup, Hold & Clock Slack Analysis on Basys 3 Across Frequencies", "Page 15"),
        ("TABLE VIII", "Comparative Performance Evaluation (Base Paper ASIC vs. FPGA Basys 3)", "Page 17")
    ]
    return create_styled_table(headers, tables, col_widths, total_width=9200, align="center")

def build_list_of_figures_table():
    headers = ["Figure No.", "Figure Caption / Description", "Page No."]
    col_widths = [1200, 6800, 1200]
    figures = [
        ("Fig. 1", "Three-Level 2-D DWT Pyramidal Decomposition & Subbands on Cameraman", "Page 8"),
        ("Fig. 2", "Cycle-Accurate Vivado Behavioral Simulation Waveforms Showing Output Streaming", "Page 14"),
        ("Fig. 3", "Visual Reconstruction Gallery Across Diverse Benchmark Images (Lena, Boat, etc.)", "Page 13"),
        ("Fig. 4", "Quantitative Reconstruction Quality (PSNR & SSIM) and Bit-True Error Curves", "Page 13"),
        ("Fig. 5", "Vivado Post-Route Device Floorplan & Silicon Placement on Digilent Basys 3", "Page 15"),
        ("Fig. 6", "Vivado Design Timing Summary Showing Zero Failing Endpoints (WNS = +3.368 ns)", "Page 15"),
        ("Fig. 7", "Post-Implementation Resource Utilization & Power Summary (0% DSP, 159 mW)", "Page 16")
    ]
    return create_styled_table(headers, figures, col_widths, total_width=9200, align="center")

print("Tables and definitions ready.")
