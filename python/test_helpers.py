"""
================================================================================
generate_comprehensive_report_v2.py
Upgraded Comprehensive Final Year Project Report Generator for Batch 19
Title: An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT
Vasavi College of Engineering (Autonomous), Hyderabad - Department of ECE

Enhancements:
  1. Professional INDEX Table (Page 5) replacing ragged dot leaders with exact
     clean columns (S.No. | Title / Chapter Description | Page No.)
  2. Dedicated LIST OF TABLES & LIST OF FIGURES Tables (Page 6)
  3. Seamless Page 7 transition into IEEE TVLSI 2-column paper (Full-width Author
     banner followed by 2-column body)
  4. Deep integration of Base Paper (Dai et al., IEEE TVLSI May 2025) calculations:
     - Modified flipping formulas (Equations 2a to 2h)
     - 51N-bit Transpose RAM storage bit-width derivation & 7.27% / 17.74% savings
     - Modified Booth Submodules A-F with 2-stage additions and error bounds
     - Critical Path Delay (CPD ≈ TA) and throughput models
     - Hardware Utilization Efficiency (HUE ≈ 100%) and folding architecture
     - Area-Delay Product (ADP) and Energy Per Image (EPI) formulations
     - Multi-level PSNR benchmark reconstruction results across standard datasets
  5. Fully synchronized hardware results matching Vivado 2018.2 post-route run on
     Digilent Basys 3 (xc7a35tcpg236-1): WNS = +3.368 ns, 1,978 LUTs, 3,700 FFs,
     0 DSPs, 159 mW power dissipation.
================================================================================
"""

import os
import zipfile
import shutil
import xml.sax.saxutil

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
                    <w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/>
                </w:tcMar>
            </w:tcPr>
            <w:p>
                <w:pPr><w:jc w:val="{align}"/><w:spacing w:before="30" w:after="30"/></w:pPr>
                {w_r(text, bold=bold, size=font_sz, color=txt_col)}
            </w:p>
        </w:tc>"""
    return f"""<w:tr>{tr_pr}{cells_xml}</w:tr>"""

def create_styled_table(headers, rows_data, col_widths, total_width=9200, align="center"):
    grid_cols = "".join([f'<w:gridCol w:w="{w}"/>' for w in col_widths])
    header_cells = [(h, "center", True, 16, "FFFFFF") for h in headers]
    header_tr = create_table_row(header_cells, col_widths, bg_color="1B365D", is_header=True, height=440)
    
    rows_tr = ""
    for i, row in enumerate(rows_data):
        bg = "F4F7FA" if i % 2 == 1 else "FFFFFF"
        formatted_cells = []
        for j, val in enumerate(row):
            txt_align = "left" if (j == 1 and len(val) > 4) else "center"
            is_bold = (j == 0) or ("SECTION" in val) or ("TABLE" in val) or ("Fig" in val) or ("PASS" in val) or ("%" in val and j == len(row)-1)
            f_size = 15 if len(row) <= 4 else 14
            t_col = "1B365D" if is_bold and j <= 1 else "000000"
            formatted_cells.append((val, txt_align, is_bold, f_size, t_col))
        rows_tr += create_table_row(formatted_cells, col_widths, bg_color=bg, is_header=False, height=360)
        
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
        rows_tr += create_table_row(formatted_cells, col_widths, bg_color=bg, is_header=False, height=300)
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

print("Helper definitions loaded successfully.")
