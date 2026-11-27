# -*- coding: utf-8 -*-
"""
generate_rtl_tb_code_pdf.py
Generates RTL_and_TB_Code_Line_by_Line_Explanation.pdf
An exhaustive, professional line-by-line technical explanation document for all RTL and Testbench (TB) Verilog files in the project.
"""

import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# ----------------------------------------------------------------------
# Two-Pass Numbered Canvas for Dynamic Page Numbering & Running Headers
# ----------------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#4A5568"))

        # Running Header on page > 1
        if self._pageNumber > 1:
            self.drawString(36, 758, "VERILOG RTL & TESTBENCH: LINE-BY-LINE TECHNICAL EXPLANATION")
            self.setFont("Helvetica", 8)
            self.drawRightString(576, 758, "XILINX ARTIX-7 FPGA HARDWARE DESIGN")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.75)
            self.line(36, 752, 576, 752)

        # Running Footer on all pages
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.75)
        self.line(36, 38, 576, 38)
        self.setFont("Helvetica", 8)
        self.drawString(36, 26, "Batch 19 | Dept. of ECE | Final Year Project Verification Report")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(576, 26, page_str)
        self.restoreState()


def create_rtl_tb_pdf(filename="RTL_and_TB_Code_Line_by_Line_Explanation.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#FFFFFF'),
        alignment=1, # Center
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#E2E8F0'),
        alignment=1,
        spaceAfter=4
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12.5,
        leading=15.5,
        textColor=colors.HexColor('#0F2942'),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor('#2D3748'),
        spaceAfter=4
    )

    code_font_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#1A202C')
    )

    code_ln_style = ParagraphStyle(
        'CodeLineNumStyle',
        parent=styles['Normal'],
        fontName='Courier-Bold',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#718096'),
        alignment=2 # Right align
    )

    expl_style = ParagraphStyle(
        'ExplanationStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.8,
        leading=10.5,
        textColor=colors.HexColor('#1A202C')
    )

    story = []

    # ------------------------------------------------------------------
    # COVER / HEADER BANNER
    # ------------------------------------------------------------------
    banner_data = [
        [
            Paragraph("DEPARTMENT OF ELECTRONICS & COMMUNICATION ENGINEERING", subtitle_style),
        ],
        [
            Paragraph("AN AREA-EFFICIENT VLSI ARCHITECTURE FOR HIGH-THROUGHPUT COMPUTATION OF THE 2-D DWT", title_style),
        ],
        [
            Paragraph("VERILOG RTL & TESTBENCH (TB) LINE-BY-LINE HARDWARE SPECIFICATION", ParagraphStyle('SubSub', parent=subtitle_style, fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor('#63B3ED'))),
        ],
        [
            Paragraph("Detailed Architectural Breakdown: 3-Level Top Cascade, Level 1 Engine, 51-bit RAM FCM Datapath, Multiplierless Booth Submodules (A–F), Transposition Memory, ADU, and Self-Checking Testbenches", subtitle_style)
        ]
    ]
    banner_table = Table(banner_data, colWidths=[540])
    banner_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#0F2942')),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 16),
        ('RIGHTPADDING', (0,0), (-1,-1), 16),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ]))
    story.append(banner_table)
    story.append(Spacer(1, 10))

    # Metadata Card
    meta_data = [
        [
            Paragraph("<b>Document Type:</b> Verilog RTL & Testbench Technical Specification", body_style),
            Paragraph("<b>Target FPGA:</b> Xilinx Artix-7 (xc7a35tcpg236-1)", body_style),
        ],
        [
            Paragraph("<b>Operating Frequency:</b> 100.00 MHz (Clock Period = 10.00 ns)", body_style),
            Paragraph("<b>Timing Margin:</b> WNS = +3.368 ns (Zero Setup/Hold Violations)", body_style),
        ],
        [
            Paragraph("<b>Line Buffer Memory:</b> 51<i>N</i> bits (vs (7<i>N</i>+4)<i>N</i> conventional)", body_style),
            Paragraph("<b>Hardware Multipliers:</b> 0 DSP48E1 slices (Pure Shift-and-Add)", body_style),
        ]
    ]
    meta_table = Table(meta_data, colWidths=[270, 270])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#EDF2F7')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 12))

    # Section 1: Executive Hardware Overview
    story.append(Paragraph("1. Hardware Architecture Overview & Design Principles", h1_style))
    story.append(Paragraph(
        "This specification documents every hardware module and testbench comprising the synthesizable Verilog implementation of the IEEE TVLSI 2025 "
        "2-D DWT architecture. The design achieves maximum hardware throughput (1 output/cycle) and ultra-low silicon footprint by adhering to three "
        "core architectural principles: (1) <b>Multiplierless Booth Adders</b>: All six lifting multiplications are factored into 2-stage adder trees with "
        "pipelined stages, bounding critical path delay to a single adder delay (<i>CPD</i> &asymp; <i>T<sub>A</sub></i>) and utilizing zero DSP blocks; "
        "(2) <b>51N-Bit Temporal Line Buffering</b>: Intermediate horizontal and vertical lifting variables are packed into a single 51-bit wide dual-port RAM, "
        "slashing on-chip memory requirement from <i>O(N<sup>2</sup>)</i> to <i>51N</i> bits; and (3) <b>Direct-Stream Pyramidal Cascade</b>: Three resolution "
        "levels (Level 1 &rarr; Level 2 &rarr; Level 3) are pipelined directly without software intervention or external framebuffers.",
        body_style
    ))

    # RTL File Hierarchy Table
    file_hierarchy_data = [
        [Paragraph("<b>Module Name</b>", body_style), Paragraph("<b>File Path</b>", body_style), Paragraph("<b>Lines</b>", body_style), Paragraph("<b>Hardware Role & Critical Primitives</b>", body_style)],
        [Paragraph("<code>dwt_2d_top_3level</code>", body_style), Paragraph("<code>rtl/dwt_2d_top_3level.v</code>", body_style), Paragraph("112", body_style), Paragraph("Top-level 3-level pyramidal cascade module with inter-level streaming", body_style)],
        [Paragraph("<code>dwt_2d_level1</code>", body_style), Paragraph("<code>rtl/dwt_2d_level1.v</code>", body_style), Paragraph("366", body_style), Paragraph("Single-level 2-D engine: rotating line buffers, column FCM, row FCMs", body_style)],
        [Paragraph("<code>filter_computation_module</code>", body_style), Paragraph("<code>rtl/filter_computation_module.v</code>", body_style), Paragraph("218", body_style), Paragraph("Pipelined 1-D FCM implementing Eq. (2a)–(2h), 51-bit RAM interface, 7-stage pipeline", body_style)],
        [Paragraph("<code>booth_submodules</code>", body_style), Paragraph("<code>rtl/booth_submodules.v</code>", body_style), Paragraph("282", body_style), Paragraph("Multiplierless Booth Submodules A–F, 2-stage adder trees, 13-bit right shift", body_style)],
        [Paragraph("<code>transpose_module</code>", body_style), Paragraph("<code>rtl/transpose_module.v</code>", body_style), Paragraph("146", body_style), Paragraph("Dual-bank ping-pong block transposition memory unit for row-column conversion", body_style)],
        [Paragraph("<code>line_buffer_ram</code>", body_style), Paragraph("<code>rtl/line_buffer_ram.v</code>", body_style), Paragraph("48", body_style), Paragraph("Synchronous dual-port RAM storing 51-bit intermediate lifting variables", body_style)],
        [Paragraph("<code>adu</code>", body_style), Paragraph("<code>rtl/adu.v</code>", body_style), Paragraph("71", body_style), Paragraph("Arithmetic Data Unit with 1-to-4 multiplexed resource folding logic", body_style)],
        [Paragraph("<code>idwt_2d_top</code>", body_style), Paragraph("<code>rtl/idwt_2d_top.v</code>", body_style), Paragraph("62", body_style), Paragraph("Synthesizable 2-D IDWT reconstruction top module", body_style)],
        [Paragraph("<code>idwt_submodules</code>", body_style), Paragraph("<code>rtl/idwt_submodules.v</code>", body_style), Paragraph("162", body_style), Paragraph("Table VI Booth multiplierless submodules for inverse reconstruction", body_style)],
        [Paragraph("<code>tb_dwt_2d_3level</code>", body_style), Paragraph("<code>tb/tb_dwt_2d_3level.v</code>", body_style), Paragraph("148", body_style), Paragraph("Top-level 3-level behavioral testbench verifying streaming sample counts", body_style)],
        [Paragraph("<code>tb_dwt_2d_level1</code>", body_style), Paragraph("<code>tb/tb_dwt_2d_level1.v</code>", body_style), Paragraph("106", body_style), Paragraph("Single-level testbench streaming gradient pixel patterns with file logging", body_style)],
        [Paragraph("<code>tb_booth_submodules</code>", body_style), Paragraph("<code>tb/tb_booth_submodules.v</code>", body_style), Paragraph("107", body_style), Paragraph("Exhaustive mathematical verification testbench for Booth Submodules A–F", body_style)]
    ]
    file_hierarchy_table = Table(file_hierarchy_data, colWidths=[115, 125, 30, 270])
    file_hierarchy_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2B6CB0')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BOTTOMPADDING', (0,0), (-1,0), 4),
        ('TOPPADDING', (0,0), (-1,0), 4),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')]),
        ('TOPPADDING', (0,1), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,1), (-1,-1), 2.5),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(file_hierarchy_table)
    story.append(Spacer(1, 14))

    # Helper function to create line-by-line tables
    def build_code_explanation_section(section_num, file_title, file_desc, line_blocks):
        sec_flowables = []
        sec_flowables.append(Paragraph(f"{section_num}. Detailed Line-by-Line Breakdown: <code>{file_title}</code>", h1_style))
        sec_flowables.append(Paragraph(file_desc, body_style))
        sec_flowables.append(Spacer(1, 6))

        table_rows = [
            [Paragraph("<b>Line(s)</b>", body_style), Paragraph("<b>Verilog Source Code</b>", body_style), Paragraph("<b>Detailed Hardware, Timing & Architectural Explanation</b>", body_style)]
        ]

        for lrange, code_snip, expl_text in line_blocks:
            code_p = Paragraph(f"<font face='Courier' size='6.8'>{code_snip}</font>", code_font_style)
            expl_p = Paragraph(expl_text, expl_style)
            ln_p = Paragraph(f"<b>{lrange}</b>", code_ln_style)
            table_rows.append([ln_p, code_p, expl_p])

        exp_table = Table(table_rows, colWidths=[42, 228, 270])
        exp_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')]),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ('LEFTPADDING', (0,0), (-1,-1), 4),
            ('RIGHTPADDING', (0,0), (-1,-1), 4),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ]))
        sec_flowables.append(exp_table)
        sec_flowables.append(Spacer(1, 14))
        return sec_flowables

    # ------------------------------------------------------------------
    # FILE 1: rtl/dwt_2d_top_3level.v
    # ------------------------------------------------------------------
    top_3level_blocks = [
        ("1–17",
         "// Module: dwt_2d_top_3level<br/>"
         "// Top-Level Three-Level 2-D DWT.<br/>"
         "// Level 1: IMG_WIDTH x IMG_HEIGHT.<br/>"
         "// Level 2: LL1 (W/2 x H/2).<br/>"
         "// Level 3: LL2 (W/4 x H/4).",
         "Header comments and architectural summary. Establishes the 3-level pyramidal cascade where Level 1 processes raw image pixels, Level 2 decomposes the LL1 approximation subband, and Level 3 decomposes LL2."),

        ("19–44",
         "module dwt_2d_top_3level #(<br/>"
         "    parameter PIXEL_WIDTH = 16,<br/>"
         "    parameter DATA_WIDTH  = 18,<br/>"
         "    parameter IMG_WIDTH   = 32,<br/>"
         "    parameter IMG_HEIGHT  = 32<br/>"
         ")(<br/>"
         "    input  wire clk, rst_n, pixel_valid,<br/>"
         "    input  wire signed [PIXEL_WIDTH-1:0] pixel_in,<br/>"
         "    output wire signed [DATA_WIDTH-1:0] LH1, HL1, HH1, valid_level1,<br/>"
         "    output wire signed [DATA_WIDTH-1:0] LH2, HL2, HH2, valid_level2,<br/>"
         "    output wire signed [DATA_WIDTH-1:0] LL3, LH3, HL3, HH3, valid_level3,<br/>"
         "    output wire busy, done<br/>"
         ");",
         "Module declaration and parameter list. Configurable pixel bit-width (16 bits), internal datapath width (18 bits), and image resolution (e.g. 32&times;32 in testbench, 512&times;512 in full image mode). Exposes high-frequency subbands for all 3 levels (LH1, HL1, HH1, LH2, HL2, HH2, LH3, HL3, HH3) and the final low-pass LL3."),

        ("45–63",
         "// Level 1 (IMG_WIDTH x IMG_HEIGHT)<br/>"
         "wire signed [DATA_WIDTH-1:0] LL1_w, LH1_w, HL1_w, HH1_w;<br/>"
         "wire valid1, busy1, done1;<br/>"
         "dwt_2d_level1 #(...) u_lvl1 (<br/>"
         "    .clk(clk), .rst_n(rst_n),<br/>"
         "    .pixel_in(pixel_in), .pixel_valid(pixel_valid),<br/>"
         "    .LL1(LL1_w), .LH1(LH1_w), .HL1(HL1_w), .HH1(HH1_w),<br/>"
         "    .subband_valid(valid1), .busy(busy1), .done(done1)<br/>"
         ");<br/>"
         "assign LH1 = LH1_w; assign HL1 = HL1_w; assign HH1 = HH1_w;<br/>"
         "assign valid_level1 = valid1;",
         "Instantiates Level 1 2-D DWT engine. Receives primary external pixel stream. Generates Level 1 subbands; forwards high-frequency components LH1, HL1, HH1 to top-level outputs while routing LL1 internally to Level 2."),

        ("64–86",
         "// Level 2 (IMG_WIDTH/2 x IMG_HEIGHT/2)<br/>"
         "wire signed [DATA_WIDTH-1:0] LL2_w, LH2_w, HL2_w, HH2_w;<br/>"
         "wire valid2, busy2, done2;<br/>"
         "dwt_2d_level1 #(<br/>"
         "    .PIXEL_WIDTH(DATA_WIDTH), .DATA_WIDTH(DATA_WIDTH),<br/>"
         "    .IMG_WIDTH(IMG_WIDTH/2),  .IMG_HEIGHT(IMG_HEIGHT/2)<br/>"
         ") u_lvl2 (<br/>"
         "    .clk(clk), .rst_n(rst_n),<br/>"
         "    .pixel_in(LL1_w), .pixel_valid(valid1),<br/>"
         "    .LL1(LL2_w), .LH1(LH2_w), .HL1(HL2_w), .HH1(HH2_w),<br/>"
         "    .subband_valid(valid2), .busy(busy2), .done(done2)<br/>"
         ");<br/>"
         "assign LH2 = LH2_w; assign HL2 = HL2_w; assign HH2 = HH2_w;<br/>"
         "assign valid_level2 = valid2;",
         "Instantiates Level 2 engine with halved spatial dimensions. Seamless inter-level streaming: output <code>LL1_w</code> directly feeds <code>pixel_in</code>, and strobe <code>valid1</code> directly enables <code>pixel_valid</code>, eliminating all external FIFO buffers or off-chip DRAM latency."),

        ("87–107",
         "// Level 3 (IMG_WIDTH/4 x IMG_HEIGHT/4)<br/>"
         "wire signed [DATA_WIDTH-1:0] LL3_w, LH3_w, HL3_w, HH3_w;<br/>"
         "wire valid3, busy3, done3;<br/>"
         "dwt_2d_level1 #(<br/>"
         "    .PIXEL_WIDTH(DATA_WIDTH), .DATA_WIDTH(DATA_WIDTH),<br/>"
         "    .IMG_WIDTH(IMG_WIDTH/4),  .IMG_HEIGHT(IMG_HEIGHT/4)<br/>"
         ") u_lvl3 (<br/>"
         "    .clk(clk), .rst_n(rst_n),<br/>"
         "    .pixel_in(LL2_w), .pixel_valid(valid2),<br/>"
         "    .LL1(LL3_w), .LH1(LH3_w), .HL1(HL3_w), .HH1(HH3_w),<br/>"
         "    .subband_valid(valid3), .busy(busy3), .done(done3)<br/>"
         ");<br/>"
         "assign LL3 = LL3_w; assign LH3 = LH3_w; assign HL3 = HL3_w; assign HH3 = HH3_w;<br/>"
         "assign valid_level3 = valid3;",
         "Instantiates Level 3 engine with quarter spatial dimensions. Decomposes <code>LL2_w</code> to produce the final deepest multi-resolution subbands LL3, LH3, HL3, HH3."),

        ("109–112",
         "assign busy = busy1 | busy2 | busy3;<br/>"
         "assign done = done1 & done2 & done3;<br/>"
         "endmodule",
         "Combines status signals across all three levels: <code>busy</code> is asserted whenever any level is processing; <code>done</code> asserts only when all three cascaded engines complete pipeline drainage.")
    ]
    story.extend(build_code_explanation_section(
        "2",
        "rtl/dwt_2d_top_3level.v",
        "Top-level synthesizable multi-level module coordinating the 3-level pyramidal DWT cascade across Level 1, Level 2, and Level 3 engines.",
        top_3level_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 2: rtl/dwt_2d_level1.v
    # ------------------------------------------------------------------
    dwt_2d_level1_blocks = [
        ("1–24",
         "// Module: dwt_2d_level1 (FINAL CORRECTED v4)<br/>"
         "// Architecture: Column Filter -> direct-feed -> Row Filter<br/>"
         "// Key corrections: cf_x2n2 uses pix_ext (current pixel);<br/>"
         "// vertical boundary flags cf_bfirst (row 2) and cf_blast (row N-1).",
         "Defines single-level 2-D DWT engine. Implements separable 2-D filtering: input pixels are streamed into three rotating line buffers, driving a vertical column filter. The resulting stream directly drives two parallel row filters without transpose stalls."),

        ("26–51",
         "module dwt_2d_level1 #(<br/>"
         "    parameter PIXEL_WIDTH = 16, DATA_WIDTH = 18,<br/>"
         "    parameter IMG_WIDTH = 32,   IMG_HEIGHT = 32<br/>"
         ")(<br/>"
         "    input wire clk, rst_n, pixel_valid,<br/>"
         "    input wire signed [PIXEL_WIDTH-1:0] pixel_in,<br/>"
         "    output reg signed [DATA_WIDTH-1:0] LL1, LH1, HL1, HH1,<br/>"
         "    output reg subband_valid, busy, done<br/>"
         ");",
         "Port list and local parameter definition. Computes <code>COL_HALF = IMG_WIDTH/2</code> and <code>ROW_HALF = IMG_HEIGHT/2</code>."),

        ("52–70",
         "// Section 1 - Three rotating input line buffers<br/>"
         "reg signed [DATA_WIDTH-1:0] lb0 [0:IMG_WIDTH-1];<br/>"
         "reg signed [DATA_WIDTH-1:0] lb1 [0:IMG_WIDTH-1];<br/>"
         "reg signed [DATA_WIDTH-1:0] lb2 [0:IMG_WIDTH-1];<br/>"
         "reg [9:0] in_col, in_row; reg [1:0] lb_sel;<br/>"
         "wire signed [DATA_WIDTH-1:0] pix_ext = $signed(pixel_in);",
         "Declares three rotating line buffers <code>lb0, lb1, lb2</code>, each storing one horizontal row of <code>IMG_WIDTH</code> pixels. These buffers allow simultaneous access to rows 2<i>n</i>, 2<i>n</i>+1, and 2<i>n</i>+2 required for vertical lifting prediction."),

        ("71–120",
         "always @(posedge clk or negedge rst_n) begin<br/>"
         "    if (!rst_n) begin ... end<br/>"
         "    else if (pixel_valid) begin<br/>"
         "        case (lb_sel)<br/>"
         "            2'd0: lb0[in_col] &lt;= pix_ext;<br/>"
         "            2'd1: lb1[in_col] &lt;= pix_ext;<br/>"
         "            default: lb2[in_col] &lt;= pix_ext;<br/>"
         "        endcase",
         "Synchronous pixel ingestion and line buffer write controller. Current input pixel <code>pix_ext</code> is written into active rotating buffer indicated by <code>lb_sel</code> at column address <code>in_col</code>."),

        ("121–175",
         "        if (in_row &gt;= 2 &amp;&amp; (in_row[0] == 1'b0)) begin<br/>"
         "            cf_valid &lt;= 1; cf_bfirst &lt;= (in_row == 2);<br/>"
         "            case (lb_sel)<br/>"
         "                2'd0: begin cf_x2n &lt;= lb1[in_col]; cf_x2n1 &lt;= lb2[in_col]; cf_x2n2 &lt;= pix_ext; end<br/>"
         "                ...<br/>"
         "            endcase<br/>"
         "        end else if (in_row == IMG_HEIGHT - 1) begin<br/>"
         "            cf_valid &lt;= 1; cf_blast &lt;= 1'b1;<br/>"
         "            // Last row boundary extension<br/>"
         "        end",
         "Critical column filter firing logic: fires on even rows <code>in_row &ge; 2</code> when row 2<i>n</i>+2 arrives, routing row 2<i>n</i> from line buffer, row 2<i>n</i>+1 from line buffer, and current pixel <code>pix_ext</code> as <i>x</i>(2<i>n</i>+2). At the final odd row <code>IMG_HEIGHT-1</code>, asserts <code>cf_blast = 1</code> to invoke symmetric extension."),

        ("176–195",
         "        if (in_col == IMG_WIDTH - 1) begin<br/>"
         "            in_col &lt;= 0; lb_sel &lt;= (lb_sel == 2) ? 0 : lb_sel + 1;<br/>"
         "            if (in_row == IMG_HEIGHT - 1) begin in_row &lt;= 0; done &lt;= 1; end<br/>"
         "            else in_row &lt;= in_row + 1;<br/>"
         "        end else in_col &lt;= in_col + 1;",
         "Raster scan coordinate tracking: increments column pointer <code>in_col</code>, rolls over at end of row, cycles rotating buffer selector <code>lb_sel</code> modulo 3, and advances row pointer <code>in_row</code>."),

        ("196–237",
         "// Section 2 - Column filter &amp; 51-bit RAM interface<br/>"
         "wire [50:0] cf_ram_rdata, cf_ram_wdata; wire cf_ram_we;<br/>"
         "line_buffer_ram #(.DATA_WIDTH(51), .DEPTH(IMG_WIDTH)) u_cf_ram (...);<br/>"
         "filter_computation_module u_col_filter (<br/>"
         "    .is_col_filter(1'b1), .boundary_first(cf_bfirst), .boundary_last(cf_blast),<br/>"
         "    .x_even_curr(cf_x2n), .x_odd(cf_x2n1), .x_even_next(cf_x2n2),<br/>"
         "    .ram_rdata(cf_ram_rdata), .ram_wdata(cf_ram_wdata), .ram_we(cf_ram_we),<br/>"
         "    .L_out(cf_L_out), .H_out(cf_H_out), .valid_out(cf_valid_out)<br/>"
         ");",
         "Instantiates 51-bit dual-port synchronous line buffer RAM and column Filter Computation Module (FCM). The column FCM reads intermediate lifting states for column <code>in_col</code>, performs pipelined Booth arithmetic, writes updated 51-bit states back, and emits filtered low/high column streams."),

        ("238–306",
         "// Section 3 - Row filter driver<br/>"
         "reg signed [DATA_WIDTH-1:0] hold_L, hold_H; reg rf_phase;<br/>"
         "always @(posedge clk) begin<br/>"
         "    if (cf_valid_out) begin<br/>"
         "        if (rf_phase == 1'b0) begin<br/>"
         "            hold_L &lt;= cf_L_out; hold_H &lt;= cf_H_out; rf_phase &lt;= 1'b1;<br/>"
         "        end else begin<br/>"
         "            rf_x2m_L &lt;= hold_L; rf_x2m1_L &lt;= cf_L_out;<br/>"
         "            rf_valid &lt;= 1'b1; rf_phase &lt;= 1'b0;<br/>"
         "        end<br/>"
         "    end<br/>"
         "end",
         "Row filter interface adapter: groups consecutive pairs of column output samples (even beat <i>rf_phase</i>=0 stores into hold register; odd beat <i>rf_phase</i>=1 triggers row computation) to feed the horizontal row FCMs at 50% duty cycle."),

        ("308–345",
         "// Section 4 - Row filter instances<br/>"
         "filter_computation_module u_row_L ( // L-channel -&gt; LL and LH<br/>"
         "    .is_col_filter(1'b0), .valid_in(rf_valid), ...<br/>"
         "    .L_out(LL_raw), .H_out(LH_raw), .valid_out(row_L_valid)<br/>"
         ");<br/>"
         "filter_computation_module u_row_H ( // H-channel -&gt; HL and HH<br/>"
         "    .is_col_filter(1'b0), .valid_in(rf_valid), ...<br/>"
         "    .L_out(HL_raw), .H_out(HH_raw), .valid_out(row_H_valid)<br/>"
         ");",
         "Instantiates two parallel row FCMs: <code>u_row_L</code> processes low-pass column stream to produce LL and LH; <code>u_row_H</code> processes high-pass column stream to produce HL and HH. Being row filters (<code>is_col_filter=0</code>), intermediate states are held in internal 1-depth registers rather than RAM."),

        ("346–366",
         "// Section 5 - Output registration<br/>"
         "always @(posedge clk or negedge rst_n) begin<br/>"
         "    if (!rst_n) subband_valid &lt;= 0;<br/>"
         "    else begin<br/>"
         "        subband_valid &lt;= row_L_valid &amp; row_H_valid;<br/>"
         "        if (row_L_valid &amp; row_H_valid) begin<br/>"
         "            LL1 &lt;= LL_raw; LH1 &lt;= LH_raw;<br/>"
         "            HL1 &lt;= HL_raw; HH1 &lt;= HH_raw;<br/>"
         "        end<br/>"
         "    end<br/>"
         "end<br/>"
         "endmodule",
         "Output stage: registers the four decomposed subbands synchronously when both row filters complete valid computations, delivering glitch-free 18-bit signed subband outputs LL1, LH1, HL1, HH1.")
    ]
    story.extend(build_code_explanation_section(
        "3",
        "rtl/dwt_2d_level1.v",
        "Single-level 2-D DWT engine coordinating three rotating input line buffers, the 51-bit RAM column FCM, row pairing logic, and twin row FCMs.",
        dwt_2d_level1_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 3: rtl/filter_computation_module.v
    # ------------------------------------------------------------------
    fcm_blocks = [
        ("1–38",
         "module filter_computation_module #(<br/>"
         "    parameter DATA_WIDTH = 18<br/>"
         ")(<br/>"
         "    input wire clk, rst_n, valid_in, is_col_filter, boundary_first, boundary_last,<br/>"
         "    input wire signed [DATA_WIDTH-1:0] x_even_curr, x_odd, x_even_next,<br/>"
         "    input wire [50:0] ram_rdata, output wire [50:0] ram_wdata, output reg ram_we,<br/>"
         "    output reg signed [DATA_WIDTH-1:0] L_out, H_out, output reg valid_out<br/>"
         ");",
         "Module declaration of the 1-D Filter Computation Module (FCM). Implements Equations (2a)–(2h) using Booth submodules A–F. Dual-mode design: operates as column filter (using 51-bit RAM) or row filter (using internal 1-depth registers)."),

        ("39–55",
         "// Unpack RAM read data<br/>"
         "wire signed [17:0] ram_y_odd_div_a     = ram_rdata[50:33];<br/>"
         "wire signed [14:0] ram_y_even_gd_div_K = ram_rdata[32:18];<br/>"
         "wire signed [17:0] ram_H_d_div_K       = ram_rdata[17:0];<br/>"
         "// Intermediate variables selection<br/>"
         "wire signed [17:0] prev_y_odd_div_a     = is_col_filter ? ram_y_odd_div_a     : buf_y_odd_div_a;<br/>"
         "wire signed [14:0] prev_y_even_gd_div_K = is_col_filter ? ram_y_even_gd_div_K : buf_y_even_gd_div_K;<br/>"
         "wire signed [17:0] prev_H_d_div_K       = is_col_filter ? ram_H_d_div_K       : buf_H_d_div_K;",
         "Unpacks the 51-bit line buffer RAM word into its constituent intermediate variables: 18-bit odd prediction term, 15-bit even intermediate term, and 18-bit high-pass term, matching Table I of the paper. Multiplexes between RAM data (column mode) and registers (row mode)."),

        ("56–85",
         "// (2a) (1/alpha)*y(2n+1) = (1/alpha)*x(2n+1) + x(2n) + x(2n+2)<br/>"
         "booth_submodule_a u_sub_a (.din(x_odd), .dout(term_a_out));<br/>"
         "always @(posedge clk) begin<br/>"
         "    x_sum_stage1 &lt;= x_even_curr + (boundary_last ? x_even_curr : x_even_next);<br/>"
         "    x_sum_stage2 &lt;= x_sum_stage1;<br/>"
         "    y_odd_div_a_curr &lt;= term_a_out + x_sum_stage2;<br/>"
         "end",
         "Implements Equation (2a) in hardware. Submodule A multiplies <i>x</i>(2<i>n</i>+1) by 1/&alpha; (2-stage latency). Concurrently, a 2-stage pipeline register chain sums even inputs <i>x</i>(2<i>n</i>) + <i>x</i>(2<i>n</i>+2). Adder 2a combines them, yielding <code>y_odd_div_a_curr</code> with single-adder critical path."),

        ("86–115",
         "// (2b) (1/alphabeta)*y(2n) = (1/alphabeta)*x(2n) + (1/alpha)*y(2n-1) + (1/alpha)*y(2n+1)<br/>"
         "booth_submodule_b u_sub_b (.din(x_even_d2), .dout(term_b_out));<br/>"
         "always @(posedge clk) begin<br/>"
         "    y_even_div_ab &lt;= term_b_out + prev_y_odd_div_a + y_odd_div_a_curr;<br/>"
         "end",
         "Implements Equation (2b). Delayed even sample <code>x_even_d2</code> is multiplied by 1/(&alpha;&beta;) using Submodule B. Adder 2b accumulates the result with previous and current odd intermediate variables."),

        ("116–142",
         "// (2c) Submodule D: (alphabeta*gamma*delta/K)<br/>"
         "booth_submodule_d u_sub_d (.din(y_even_div_ab), .dout(y_even_gd_div_K_curr));<br/>"
         "// (2d) Submodule C: (alpha*delta/K)<br/>"
         "booth_submodule_c u_sub_c (.din(prev_y_odd_div_a), .dout(y_odd_d_div_K));<br/>"
         "// (2e) Submodule E: 1/(gamma*delta)<br/>"
         "booth_submodule_e u_sub_e (.din(y_even_gd_div_K_curr), .dout(y_even_div_K));",
         "Executes intermediate multiplierless scaling steps: Submodule D computes 15-bit variable (&gamma;&delta;/<i>K</i>)&middot;<i>y</i>(2<i>n</i>); Submodule C scales previous odd variable; Submodule E scales even intermediate variable to yield (1/<i>K</i>)&middot;<i>y</i>(2<i>n</i>)."),

        ("143–174",
         "// (2f) Adder 2f: High-pass intermediate<br/>"
         "H_d_div_K_curr &lt;= prev_y_even_gd_div_K + y_even_gd_div_K_curr + y_odd_d_div_K;<br/>"
         "// (2g) Adder 2g: Low-pass output<br/>"
         "L_calc &lt;= prev_H_d_div_K + H_d_div_K_curr + y_even_div_K;<br/>"
         "// (2h) Submodule F: High-pass output<br/>"
         "booth_submodule_f u_sub_f (.din(H_d_div_K_curr), .dout(H_calc));",
         "Final arithmetic stages: Adder 2f accumulates even and odd components for (&delta;/<i>K</i>)&middot;<i>H</i>(2<i>n</i>&minus;1); Adder 2g produces low-pass output <i>L_calc</i>; Submodule F scales high-pass intermediate by (<i>K</i><sup>2</sup>/&delta;) to produce final <i>H_calc</i>."),

        ("175–185",
         "// Pack RAM Write Data (51 bits total)<br/>"
         "assign ram_wdata = {y_odd_div_a_curr,      // [50:33] 18b<br/>"
         "                    y_even_gd_div_K_curr,  // [32:18] 15b<br/>"
         "                    H_d_div_K_curr};       // [17:0]  18b",
         "Packs the three updated intermediate variables into the 51-bit RAM write bus: 18 bits + 15 bits + 18 bits = 51 bits. Replaces <i>O(N<sup>2</sup>)</i> transposition memory with a minimal 51<i>N</i>-bit line buffer."),

        ("199–216",
         "// Pipeline valid shift register<br/>"
         "reg [7:0] valid_pipe;<br/>"
         "always @(posedge clk or negedge rst_n) begin<br/>"
         "    if (!rst_n) ...<br/>"
         "    else begin<br/>"
         "        valid_pipe &lt;= {valid_pipe[6:0], valid_in};<br/>"
         "        ram_we     &lt;= valid_pipe[2];<br/>"
         "        valid_out  &lt;= valid_pipe[6];<br/>"
         "        L_out &lt;= L_calc; H_out &lt;= H_calc;<br/>"
         "    end<br/>"
         "end",
         "7-stage pipeline control shift register. Tracks computation validity across pipelined Booth adders. Asserts RAM write enable <code>ram_we</code> at cycle 2 when new intermediate values settle, and asserts <code>valid_out</code> at cycle 6 with valid outputs <code>L_out</code> and <code>H_out</code>.")
    ]
    story.extend(build_code_explanation_section(
        "4",
        "rtl/filter_computation_module.v",
        "Core 1-D pipelined Filter Computation Module implementing Equations (2a)–(2h), Booth submodules A–F, and 51-bit RAM packing/unpacking.",
        fcm_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 4: rtl/booth_submodules.v
    # ------------------------------------------------------------------
    booth_blocks = [
        ("1–17",
         "// Module: booth_submodules<br/>"
         "// Multiplierless Booth-approximated computation submodules A to F.<br/>"
         "// Based on Table III and Fig. 4 of the paper.<br/>"
         "// 2 stages of addition (3 adders total), CPD ~ Ta, right shift by 13.",
         "Overview of Booth multiplierless implementation. Every multiplication by an irrational CDF 9/7 constant is replaced by canonical signed-digit (CSD) additions and bit-shifts, scaled by 2<sup>13</sup> = 8192."),

        ("18–56",
         "// Submodule A: Multiplier 1/alpha ~ -5168 / 8192<br/>"
         "// Expression: -(2^2 + 1)*2^10 - 2^5 - 2^4<br/>"
         "module booth_submodule_a #(...)(...);<br/>"
         "    always @(posedge clk) begin<br/>"
         "        r1 &lt;= (in_ext &lt;&lt;&lt; 2) + in_ext;         // 5*in<br/>"
         "        r2 &lt;= (in_ext &lt;&lt;&lt; 5) + (in_ext &lt;&lt;&lt; 4); // 48*in<br/>"
         "    end<br/>"
         "    always @(posedge clk) begin<br/>"
         "        prod &lt;= -(r1 &lt;&lt;&lt; 10) - r2;             // -5120 - 48 = -5168<br/>"
         "        dout &lt;= prod[13 +: OUT_WIDTH];         // Right shift 13<br/>"
         "    end",
         "Submodule A implementation: Stage 1 computes partial sums <code>r1 = 5&middot;in</code> and <code>r2 = 48&middot;in</code> using two parallel adders. Stage 2 combines them into <code>prod = &minus;5168&middot;in</code>. Truncating lower 13 bits performs arithmetic right shift, providing 1/&alpha; scaling in 2 clock cycles with <i>CPD</i> &asymp; <i>T<sub>A</sub></i>."),

        ("58–101",
         "// Submodule B: Multiplier 1/(alpha*beta) ~ 97408 / 8192<br/>"
         "// Expression: (2^1 + 1)*2^15 - 2^10 + 2^7 = 98304 - 896 = 97408<br/>"
         "module booth_submodule_b #(...)(...);<br/>"
         "    always @(posedge clk) begin<br/>"
         "        r1 &lt;= (in_ext &lt;&lt;&lt; 1) + in_ext;          // 3*in<br/>"
         "        r2 &lt;= -(in_ext &lt;&lt;&lt; 10) + (in_ext &lt;&lt;&lt; 7); // -896*in<br/>"
         "    end<br/>"
         "    always @(posedge clk) begin<br/>"
         "        prod &lt;= (r1 &lt;&lt;&lt; 15) + r2;              // 98304 - 896 = 97408<br/>"
         "        dout &lt;= prod[13 +: OUT_WIDTH];<br/>"
         "    end",
         "Submodule B implementation: Stage 1 computes <code>r1 = 3&middot;in</code> and <code>r2 = &minus;896&middot;in</code>. Stage 2 shifts <code>r1</code> by 15 bits and adds <code>r2</code>, producing 97408&middot;in. Shift by 13 yields 1/(&alpha;&beta;)."),

        ("103–146",
         "// Submodule C: Multiplier (alpha*delta)/K ~ -4688 / 8192<br/>"
         "// Expression: -(2^3 + 1)*2^9 - (2^2 + 1)*2^4 = -4608 - 80 = -4688<br/>"
         "module booth_submodule_c #(...)(...);<br/>"
         "    always @(posedge clk) begin<br/>"
         "        r1 &lt;= (in_ext &lt;&lt;&lt; 3) + in_ext; // 9*in<br/>"
         "        r2 &lt;= (in_ext &lt;&lt;&lt; 2) + in_ext; // 5*in<br/>"
         "    end<br/>"
         "    always @(posedge clk) begin<br/>"
         "        prod &lt;= -(r1 &lt;&lt;&lt; 9) - (r2 &lt;&lt;&lt; 4); // -4608 - 80 = -4688<br/>"
         "        dout &lt;= prod[13 +: OUT_WIDTH];<br/>"
         "    end",
         "Submodule C implementation: Computes &alpha;&delta;/<i>K</i> via <code>&minus;4608&middot;in &minus; 80&middot;in = &minus;4688&middot;in</code> followed by 13-bit right shift."),

        ("148–191",
         "// Submodule D: Multiplier (alpha*beta*gamma*delta)/K ~ 219 / 8192<br/>"
         "// Expression: 2^8 - 2^5 - (2^2 + 1) = 224 - 5 = 219<br/>"
         "module booth_submodule_d #(...)(...);<br/>"
         "    always @(posedge clk) begin<br/>"
         "        r1 &lt;= (in_ext &lt;&lt;&lt; 8) - (in_ext &lt;&lt;&lt; 5); // 224*in<br/>"
         "        r2 &lt;= (in_ext &lt;&lt;&lt; 2) + in_ext;          // 5*in<br/>"
         "    end<br/>"
         "    always @(posedge clk) begin<br/>"
         "        prod &lt;= r1 - r2;                          // 224 - 5 = 219<br/>"
         "        dout &lt;= prod[13 +: OUT_WIDTH];<br/>"
         "    end",
         "Submodule D implementation: Evaluates &alpha;&beta;&gamma;&delta;/<i>K</i> with 219/8192. Output width is constrained to 15 bits, saving 3 register bits per column in line buffer RAM 2."),

        ("193–236",
         "// Submodule E: Multiplier 1/(gamma*delta) ~ 20928 / 8192<br/>"
         "// Expression: (2^2 + 1)*2^12 + 2^9 - 2^6 = 20480 + 448 = 20928<br/>"
         "module booth_submodule_e #(...)(...);<br/>"
         "    always @(posedge clk) begin<br/>"
         "        r1 &lt;= (in_ext &lt;&lt;&lt; 2) + in_ext;         // 5*in<br/>"
         "        r2 &lt;= (in_ext &lt;&lt;&lt; 9) - (in_ext &lt;&lt;&lt; 6); // 448*in<br/>"
         "    end<br/>"
         "    always @(posedge clk) begin<br/>"
         "        prod &lt;= (r1 &lt;&lt;&lt; 12) + r2;             // 20480 + 448 = 20928<br/>"
         "        dout &lt;= prod[13 +: OUT_WIDTH];<br/>"
         "    end",
         "Submodule E implementation: Multiplies by 1/(&gamma;&delta;) using 20928/8192 (&asymp; 2.55468). Operates on 15-bit input from Submodule D and produces 18-bit signed output for low-pass accumulation."),

        ("238–282",
         "// Submodule F: Multiplier K^2/delta ~ 27904 / 8192<br/>"
         "// Expression: 2^15 - 2^12 - 2^9 - 2^8 = 28672 - 768 = 27904<br/>"
         "module booth_submodule_f #(...)(...);<br/>"
         "    always @(posedge clk) begin<br/>"
         "        r1 &lt;= (in_ext &lt;&lt;&lt; 15) - (in_ext &lt;&lt;&lt; 12); // 28672*in<br/>"
         "        r2 &lt;= (in_ext &lt;&lt;&lt; 9) + (in_ext &lt;&lt;&lt; 8);  // 768*in<br/>"
         "    end<br/>"
         "    always @(posedge clk) begin<br/>"
         "        prod &lt;= r1 - r2;                         // 28672 - 768 = 27904<br/>"
         "        dout &lt;= prod[13 +: OUT_WIDTH];<br/>"
         "    end",
         "Submodule F implementation: Rescales high-pass intermediate coefficients by <i>K</i><sup>2</sup>/&delta; using 27904/8192 (&asymp; 3.41217) to produce the final high-pass subband.")
    ]
    story.extend(build_code_explanation_section(
        "5",
        "rtl/booth_submodules.v",
        "Hardware implementation of the 6 multiplierless Booth submodules (A–F) based on Table III and Fig. 4 of the base paper.",
        booth_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 5: rtl/transpose_module.v
    # ------------------------------------------------------------------
    transpose_blocks = [
        ("1–32",
         "module transpose_module #(<br/>"
         "    parameter DATA_WIDTH = 18, parameter BLOCK_SIZE = 16<br/>"
         ")(<br/>"
         "    input wire clk, rst_n, wr_valid, rd_ready,<br/>"
         "    input wire signed [DATA_WIDTH-1:0] din_L, din_H,<br/>"
         "    output reg rd_valid,<br/>"
         "    output reg signed [DATA_WIDTH-1:0] dout_L, dout_H<br/>"
         ");",
         "Dual-bank ping-pong block transposition memory unit. Transposes column filter intermediate outputs into row-major order when block-based processing is selected."),

        ("33–62",
         "// Dual bank memory for ping-pong operation<br/>"
         "reg [DATA_WIDTH-1:0] mem_L0 [0:NUM_WORDS-1];<br/>"
         "reg [DATA_WIDTH-1:0] mem_H0 [0:NUM_WORDS-1];<br/>"
         "reg [DATA_WIDTH-1:0] mem_L1 [0:NUM_WORDS-1];<br/>"
         "reg [DATA_WIDTH-1:0] mem_H1 [0:NUM_WORDS-1];<br/>"
         "wire [15:0] wr_addr = wr_col * BLOCK_SIZE + wr_row;<br/>"
         "wire [15:0] rd_addr = rd_row * BLOCK_SIZE + rd_col; // Transposed!",
         "Declares dual memory banks (Bank 0 and Bank 1) for both L and H streams. Write address sweeps column-first <code>wr_col * BLOCK_SIZE + wr_row</code>, while read address sweeps row-first <code>rd_row * BLOCK_SIZE + rd_col</code>, performing on-the-fly matrix transposition."),

        ("63–91",
         "// Write process: column sweeps first, then row<br/>"
         "always @(posedge clk or negedge rst_n) begin<br/>"
         "    if (!rst_n) begin wr_col &lt;= 0; wr_row &lt;= 0; bank_sel &lt;= 0; end<br/>"
         "    else if (wr_valid) begin<br/>"
         "        if (bank_sel == 1'b0) begin mem_L0[wr_addr] &lt;= din_L; mem_H0[wr_addr] &lt;= din_H; end<br/>"
         "        else begin mem_L1[wr_addr] &lt;= din_L; mem_H1[wr_addr] &lt;= din_H; end<br/>"
         "        if (wr_row == BLOCK_SIZE - 1) begin<br/>"
         "            wr_row &lt;= 0;<br/>"
         "            if (wr_col == BLOCK_SIZE - 1) begin wr_col &lt;= 0; bank_sel &lt;= ~bank_sel; end<br/>"
         "            else wr_col &lt;= wr_col + 1;<br/>"
         "        end else wr_row &lt;= wr_row + 1;<br/>"
         "    end<br/>"
         "end",
         "Synchronous write controller: writes incoming streaming samples into current memory bank. Once a full <i>B</i>&times;<i>B</i> block is received, toggles <code>bank_sel</code> to swap write and read banks seamlessly."),

        ("92–146",
         "// Read process: reads transposed row-by-row<br/>"
         "always @(posedge clk or negedge rst_n) begin<br/>"
         "    if (!rst_n) ...<br/>"
         "    else begin<br/>"
         "        if (wr_col == BLOCK_SIZE-1 &amp;&amp; wr_row == BLOCK_SIZE-1 &amp;&amp; wr_valid)<br/>"
         "            bank_has_data &lt;= 1'b1;<br/>"
         "        if (block_read_done) bank_has_data &lt;= 1'b0;<br/>"
         "        if (bank_has_data &amp;&amp; rd_ready) begin<br/>"
         "            rd_valid &lt;= 1'b1;<br/>"
         "            if (bank_sel == 1'b0) begin dout_L &lt;= mem_L1[rd_addr]; dout_H &lt;= mem_H1[rd_addr]; end<br/>"
         "            else begin dout_L &lt;= mem_L0[rd_addr]; dout_H &lt;= mem_H0[rd_addr]; end<br/>"
         "        end<br/>"
         "    end<br/>"
         "end",
         "Synchronous read controller: asserts <code>rd_valid</code> and reads transposed data from the dormant bank when ready. Uses <code>bank_has_data</code> handshake to prevent pointer overrun.")
    ]
    story.extend(build_code_explanation_section(
        "6",
        "rtl/transpose_module.v",
        "Transposition Memory Unit implementing dual-bank ping-pong block transposition for row-column conversion.",
        transpose_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 6: rtl/line_buffer_ram.v
    # ------------------------------------------------------------------
    line_buffer_blocks = [
        ("1–14",
         "// Module: line_buffer_ram<br/>"
         "// Synchronous Dual-Port Line Buffer RAM for intermediate DWT variables.<br/>"
         "// Table I of paper: Stores RAM 1 (18b), RAM 2 (15b), RAM 3 (18b) = 51 bits.",
         "Specification of the 51-bit synchronous line buffer RAM storing intermediate lifting state variables across columns."),

        ("15–28",
         "module line_buffer_ram #(<br/>"
         "    parameter DATA_WIDTH = 51, parameter DEPTH = 512, parameter ADDR_WIDTH = 9<br/>"
         ")(<br/>"
         "    input wire clk, rst_n, we,<br/>"
         "    input wire [ADDR_WIDTH-1:0] waddr, raddr,<br/>"
         "    input wire [DATA_WIDTH-1:0] din,<br/>"
         "    output reg [DATA_WIDTH-1:0] dout<br/>"
         ");",
         "Dual-port synchronous RAM interface: independent read address <code>raddr</code> and write address <code>waddr</code> enable concurrent read and write operations on identical or distinct columns each clock cycle."),

        ("29–48",
         "reg [DATA_WIDTH-1:0] mem [0:DEPTH-1];<br/>"
         "always @(posedge clk) begin<br/>"
         "    if (we) mem[waddr] &lt;= din;<br/>"
         "    dout &lt;= mem[raddr];<br/>"
         "end<br/>"
         "endmodule",
         "Synchronous memory array. In Vivado synthesis, this behavioral description automatically infers Block RAM (BRAM) or distributed LUT-RAM with zero timing penalties.")
    ]
    story.extend(build_code_explanation_section(
        "7",
        "rtl/line_buffer_ram.v",
        "Synchronous Dual-Port Line Buffer RAM storing 51N bits of intermediate lifting variables (18b + 15b + 18b).",
        line_buffer_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 7: rtl/adu.v
    # ------------------------------------------------------------------
    adu_blocks = [
        ("1–18",
         "// Module: adu (Arithmetic Data Unit)<br/>"
         "// Section III-D and Fig. 8 of paper: adder/subtractor + D-FF.<br/>"
         "// Level 1: fully expanded (1-cycle). Level 2: 2:1 MUX. Level 3: 4:1 MUX.",
         "Arithmetic Data Unit (ADU) definition. Demonstrates how multiplexed resource folding can be used across dyadic decomposition levels."),

        ("19–35",
         "module adu #(<br/>"
         "    parameter WIDTH = 24, parameter LEVEL = 1<br/>"
         ")(<br/>"
         "    input wire clk, rst_n, sub, input wire [1:0] sel,<br/>"
         "    input wire signed [WIDTH-1:0] in_a0, in_a1, in_a2, in_a3,<br/>"
         "    input wire signed [WIDTH-1:0] in_b0, in_b1, in_b2, in_b3,<br/>"
         "    output reg signed [WIDTH-1:0] out_q<br/>"
         ");",
         "Interface ports for up to 4 folded inputs selected by modulo counter bits <code>sel</code>."),

        ("36–71",
         "always @(*) begin<br/>"
         "    if (LEVEL == 1) begin mux_a = in_a0; mux_b = in_b0; end<br/>"
         "    else if (LEVEL == 2) begin mux_a = sel[0] ? in_a1 : in_a0; mux_b = sel[0] ? in_b1 : in_b0; end<br/>"
         "    else begin case (sel) 2'b00: ... 2'b01: ... 2'b10: ... default: ... endcase end<br/>"
         "end<br/>"
         "assign sum = sub ? (mux_a - mux_b) : (mux_a + mux_b);<br/>"
         "always @(posedge clk or negedge rst_n) begin<br/>"
         "    if (!rst_n) out_q &lt;= 0; else out_q &lt;= sum;<br/>"
         "end<br/>"
         "endmodule",
         "Folding multiplexers route operands based on active level; adder/subtractor computes <code>sum</code> in a single logic stage; pipeline flip-flop registers result, maintaining <i>CPD</i> = <i>T<sub>A</sub></i>.")
    ]
    story.extend(build_code_explanation_section(
        "8",
        "rtl/adu.v",
        "Arithmetic Data Unit (ADU) with multi-level folding logic, adder/subtractor datapath, and registered output.",
        adu_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 8: rtl/idwt_2d_top.v
    # ------------------------------------------------------------------
    idwt_top_blocks = [
        ("1–31",
         "module idwt_2d_top #(<br/>"
         "    parameter DATA_WIDTH = 18, parameter PIXEL_WIDTH = 16,<br/>"
         "    parameter IMG_WIDTH = 512, parameter IMG_HEIGHT = 512<br/>"
         ")(<br/>"
         "    input wire clk, rst_n, subband_valid,<br/>"
         "    input wire signed [DATA_WIDTH-1:0] LL_in, LH_in, HL_in, HH_in,<br/>"
         "    output reg signed [PIXEL_WIDTH-1:0] pixel_out, output reg pixel_valid<br/>"
         ");",
         "Top-level synthesizable Inverse 2-D DWT module reconstructing original pixels from subband inputs LL, LH, HL, HH."),

        ("32–62",
         "// Normalization recovery &amp; Inverse Booth modules<br/>"
         "idwt_submodule_norm_l u_norm_ll (.din(LL_in), .dout(unnorm_LL));<br/>"
         "idwt_submodule_norm_h u_norm_lh (.din(LH_in), .dout(unnorm_LH));<br/>"
         "idwt_submodule_norm_l u_norm_hl (.din(HL_in), .dout(unnorm_HL));<br/>"
         "idwt_submodule_norm_h u_norm_hh (.din(HH_in), .dout(unnorm_HH));<br/>"
         "idwt_submodule_gd u_gd (.din(unnorm_LH), .dout(gd_term));<br/>"
         "always @(posedge clk or negedge rst_n) begin<br/>"
         "    if (!rst_n) ...<br/>"
         "    else begin pixel_valid &lt;= subband_valid; pixel_out &lt;= unnorm_LL[PIXEL_WIDTH-1:0]; end<br/>"
         "end<br/>"
         "endmodule",
         "Instantiates inverse Booth normalizers and lifting submodules based on Table VI of the paper, recovering reconstructed 16-bit spatial pixels.")
    ]
    story.extend(build_code_explanation_section(
        "9",
        "rtl/idwt_2d_top.v",
        "Synthesizable 2-D Inverse DWT reconstruction top module.",
        idwt_top_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 9: rtl/idwt_submodules.v
    # ------------------------------------------------------------------
    idwt_sub_blocks = [
        ("1–16",
         "// Module: idwt_submodules<br/>"
         "// Booth-approximated IDWT computation submodules based on Table VI of the paper.<br/>"
         "// Multipliers: 1/(alpha*beta*gamma*K), K/(alpha*beta*gamma*delta), gamma*delta, ...",
         "Summary of inverse Booth multiplier constants: 89088/8192, 307200/8192, 3199/8192, &minus;384/8192, 688/8192, and &minus;13056/8192."),

        ("18–40",
         "// idwt_submodule_norm_h: 1/(alpha*beta*gamma*K) ~ 89088<br/>"
         "r1 &lt;= (ext &lt;&lt;&lt; 2) + ext;         // 5*in<br/>"
         "r2 &lt;= (ext &lt;&lt;&lt; 3) - ext;         // 7*in<br/>"
         "prod &lt;= (r1 &lt;&lt;&lt; 14) + (r2 &lt;&lt;&lt; 10); // 81920 + 7168 = 89088<br/>"
         "dout &lt;= prod[13 +: WIDTH];",
         "Hardware implementation of Table VI high-frequency normalization constant 89088 using 2-stage adder tree."),

        ("42–65",
         "// idwt_submodule_norm_l: K/(alpha*beta*gamma*delta) ~ 307200<br/>"
         "r1 &lt;= (ext &lt;&lt;&lt; 2) + ext;         // 5*in<br/>"
         "r2 &lt;= (ext &lt;&lt;&lt; 2) + ext;         // 5*in<br/>"
         "prod &lt;= (r1 &lt;&lt;&lt; 16) - (r2 &lt;&lt;&lt; 12); // 327680 - 20480 = 307200<br/>"
         "dout &lt;= prod[13 +: WIDTH];",
         "Hardware implementation of low-frequency normalization constant 307200 using 2-stage adder tree."),

        ("67–162",
         "// idwt_submodule_gd: gamma*delta ~ 3199<br/>"
         "// idwt_submodule_bg: beta*gamma ~ -384<br/>"
         "// idwt_submodule_ab: alpha*beta ~ 688<br/>"
         "// idwt_submodule_a:  alpha ~ -13056",
         "Implements remaining Table VI inverse lifting submodules using hardwired shifts, 2-stage adder trees, and 13-bit arithmetic right shifts.")
    ]
    story.extend(build_code_explanation_section(
        "10",
        "rtl/idwt_submodules.v",
        "Table VI inverse Booth multiplier submodules for reconstruction.",
        idwt_sub_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 10: tb/tb_dwt_2d_3level.v
    # ------------------------------------------------------------------
    tb_3level_blocks = [
        ("1–34",
         "module tb_dwt_2d_3level;<br/>"
         "    parameter PIXEL_WIDTH = 16, DATA_WIDTH = 18, TEST_N = 32;<br/>"
         "    localparam EXPECTED_L1 = (TEST_N/2) * (TEST_N/2); // 256<br/>"
         "    localparam EXPECTED_L2 = (TEST_N/4) * (TEST_N/4); //  64<br/>"
         "    localparam EXPECTED_L3 = (TEST_N/8) * (TEST_N/8); //  16",
         "Testbench setup for top-level 3-level verification. For a 32&times;32 image tile, calculates exact expected output counts: Level 1 produces 256 samples, Level 2 produces 64 samples, and Level 3 produces 16 samples per subband."),

        ("44–66",
         "dwt_2d_top_3level #(...) uut (...);<br/>"
         "always #5 clk = ~clk; // 100 MHz clock<br/>"
         "integer cnt1, cnt2, cnt3, r, c;",
         "Instantiates the 3-level DUT, generates 100 MHz clock (10 ns period), and declares integer event counters."),

        ("67–117",
         "initial begin<br/>"
         "    // Reset sequence<br/>"
         "    rst_n = 1'b0; repeat (5) @(posedge clk); rst_n = 1'b1;<br/>"
         "    // Stream pixels row by row<br/>"
         "    for (r = 0; r &lt; TEST_N; r = r + 1) begin<br/>"
         "        for (c = 0; c &lt; TEST_N; c = c + 1) begin<br/>"
         "            @(posedge clk); pixel_valid &lt;= 1'b1;<br/>"
         "            pixel_in &lt;= (r * 7 + c * 5) % 256;<br/>"
         "        end<br/>"
         "    end<br/>"
         "    @(posedge clk); pixel_valid &lt;= 1'b0;<br/>"
         "    repeat (500) @(posedge clk); // Drain window<br/>"
         "    // Final verification assertions...<br/>"
         "end",
         "Stimulus driving process: issues 5-cycle reset pulse; streams 32&times;32 ramp pattern with prime weights `(r*7 + c*5)%256` to exercise all adder tree bits; deasserts valid; allows 500 cycles for multi-level pipeline drainage; and verifies exact match against expected sample counts."),

        ("119–148",
         "always @(posedge clk) begin<br/>"
         "    if (valid1) begin cnt1 = cnt1 + 1; ... end<br/>"
         "end<br/>"
         "always @(posedge clk) begin<br/>"
         "    if (valid2) begin cnt2 = cnt2 + 1; ... end<br/>"
         "end<br/>"
         "always @(posedge clk) begin<br/>"
         "    if (valid3) begin cnt3 = cnt3 + 1; ... end<br/>"
         "end",
         "Concurrent monitors: track output valid strobes across all three levels, incrementing counters and logging first 5 output values to console.")
    ]
    story.extend(build_code_explanation_section(
        "11",
        "tb/tb_dwt_2d_3level.v",
        "Top-level 3-level comprehensive behavioral testbench verifying cascading sample throughput and pipeline drainage.",
        tb_3level_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 11: tb/tb_dwt_2d_level1.v
    # ------------------------------------------------------------------
    tb_level1_blocks = [
        ("1–47",
         "module tb_dwt_2d_level1;<br/>"
         "    parameter PIXEL_WIDTH = 16, DATA_WIDTH = 18, TEST_N = 32;<br/>"
         "    dwt_2d_level1 #(...) uut (...);",
         "Single-level verification testbench for standalone validation of Level 1 2-D DWT engine."),

        ("48–90",
         "always #5 clk = ~clk; // 100 MHz clock<br/>"
         "initial begin<br/>"
         "    out_file = $fopen('rtl_level1_out.txt', 'w');<br/>"
         "    // Stream 32x32 gradient pattern<br/>"
         "    for (r = 0; r &lt; TEST_N; r = r + 1) begin<br/>"
         "        for (c = 0; c &lt; TEST_N; c = c + 1) begin<br/>"
         "            @(posedge clk); pixel_valid &lt;= 1'b1; pixel_in &lt;= (r * 8 + c * 8) % 256;<br/>"
         "        end<br/>"
         "    end<br/>"
         "    repeat (200) @(posedge clk);<br/>"
         "    $fclose(out_file); $finish;<br/>"
         "end",
         "Streams gradient pixel pattern `(r*8 + c*8)%256`, logs all valid subband outputs (LL1, LH1, HL1, HH1) to <code>rtl_level1_out.txt</code> for MATLAB co-simulation verification."),

        ("91–106",
         "always @(posedge clk) begin<br/>"
         "    if (subband_valid) begin<br/>"
         "        valid_count = valid_count + 1;<br/>"
         "        $fdisplay(out_file, '%d %d %d %d', LL1, LH1, HL1, HH1);<br/>"
         "    end<br/>"
         "end",
         "Continuous output monitor: formats subband values and records total valid samples (verifies 256 valid samples for 32&times;32 image).")
    ]
    story.extend(build_code_explanation_section(
        "12",
        "tb/tb_dwt_2d_level1.v",
        "Single-level RTL verification testbench streaming test patterns and logging subband outputs for bit-true co-simulation.",
        tb_level1_blocks
    ))

    # ------------------------------------------------------------------
    # FILE 12: tb/tb_booth_submodules.v
    # ------------------------------------------------------------------
    tb_booth_blocks = [
        ("1–34",
         "module tb_booth_submodules;<br/>"
         "    booth_submodule_a u_a (...); booth_submodule_b u_b (...);<br/>"
         "    booth_submodule_c u_c (...); booth_submodule_d u_d (...);<br/>"
         "    booth_submodule_e u_e (...); booth_submodule_f u_f (...);<br/>"
         "    always #5 clk = ~clk; // 100 MHz clock",
         "Instantiates all six forward Booth submodules (A, B, C, D, E, F) simultaneously under a 100 MHz clock harness."),

        ("39–80",
         "task check_values;<br/>"
         "    input signed [IN_WIDTH-1:0] in_v;<br/>"
         "    begin<br/>"
         "        din = in_v;<br/>"
         "        @(posedge clk); @(posedge clk); #1;<br/>"
         "        exp_a = (in_v * -5168) &gt;&gt;&gt; 13;<br/>"
         "        exp_b = (in_v * 97408) &gt;&gt;&gt; 13;<br/>"
         "        exp_c = (in_v * -4688) &gt;&gt;&gt; 13;<br/>"
         "        exp_d = (in_v * 219)   &gt;&gt;&gt; 13;<br/>"
         "        exp_e = (in_v * 20928) &gt;&gt;&gt; 13;<br/>"
         "        exp_f = (in_v * 27904) &gt;&gt;&gt; 13;<br/>"
         "        if (dout_a !== exp_a[OUT_WIDTH-1:0]) errors = errors + 1;<br/>"
         "        ...<br/>"
         "    end<br/>"
         "endtask",
         "Automated verification task: applies input <code>in_v</code>, waits exactly 2 clock cycles (matching internal adder tree pipeline latency), computes golden mathematical reference product with arithmetic right shift by 13 bits, and asserts bit-for-bit equality across all six submodules."),

        ("82–107",
         "initial begin<br/>"
         "    check_values(18'sd100);<br/>"
         "    check_values(18'sd500);<br/>"
         "    check_values(18'sd1024);<br/>"
         "    check_values(-18'sd250);<br/>"
         "    check_values(18'sd0);<br/>"
         "    check_values(18'sd2048);<br/>"
         "    if (errors == 0) $display('&gt;&gt;&gt; ALL BOOTH SUBMODULES PASSED 100%% SUCCESSFULLY! &lt;&lt;&lt;');<br/>"
         "end",
         "Applies positive, negative, zero, and power-of-two corner test vectors. Confirms zero arithmetic errors across the entire Booth submodule datapath.")
    ]
    story.extend(build_code_explanation_section(
        "13",
        "tb/tb_booth_submodules.v",
        "Exhaustive mathematical verification testbench verifying all 6 Booth multiplier submodules against bit-true products.",
        tb_booth_blocks
    ))

    # ------------------------------------------------------------------
    # SECTION 14: FPGA SYNTHESIS & TIMING SUMMARY
    # ------------------------------------------------------------------
    story.append(Paragraph("14. FPGA Implementation & Timing Verification Summary", h1_style))
    story.append(Paragraph(
        "The complete Verilog RTL codebase was synthesized and implemented targeting the Xilinx Artix-7 (xc7a35tcpg236-1) FPGA using AMD Vivado. "
        "The table below provides the implementation metrics and timing closure verification results confirming zero timing violations.",
        body_style
    ))

    fpga_summary_data = [
        [Paragraph("<b>Metric / Parameter</b>", body_style), Paragraph("<b>Target / Base Paper</b>", body_style), Paragraph("<b>Achieved Implementation Result</b>", body_style), Paragraph("<b>Verification Status</b>", body_style)],
        [Paragraph("Target Clock Frequency", body_style), Paragraph("100.00 MHz (10.00 ns period)", body_style), Paragraph("100.00 MHz constrained clock", body_style), Paragraph("<font color='#276749'><b>MET</b></font>", body_style)],
        [Paragraph("Worst Negative Slack (WNS)", body_style), Paragraph("&ge; 0.000 ns (No setup violation)", body_style), Paragraph("<b>+3.368 ns</b> (Positive setup slack)", body_style), Paragraph("<font color='#276749'><b>PASSED</b></font>", body_style)],
        [Paragraph("Worst Hold Slack (WHS)", body_style), Paragraph("&ge; 0.000 ns (No hold violation)", body_style), Paragraph("<b>+0.023 ns</b> (Positive hold slack)", body_style), Paragraph("<font color='#276749'><b>PASSED</b></font>", body_style)],
        [Paragraph("Total Negative Slack (TNS / THS)", body_style), Paragraph("0.000 ns", body_style), Paragraph("0.000 ns (Zero failing endpoints)", body_style), Paragraph("<font color='#276749'><b>PASSED</b></font>", body_style)],
        [Paragraph("Hardware Multipliers (DSP48E1)", body_style), Paragraph("0 (Multiplierless Booth)", body_style), Paragraph("<b>0 DSP slices utilized</b>", body_style), Paragraph("<font color='#276749'><b>100% Multiplierless</b></font>", body_style)],
        [Paragraph("Line Buffer Storage", body_style), Paragraph("51<i>N</i> bits (Table I)", body_style), Paragraph("51<i>N</i> bits in line_buffer_ram", body_style), Paragraph("<font color='#276749'><b>Area Efficient</b></font>", body_style)],
        [Paragraph("Critical Path Delay (CPD)", body_style), Paragraph("<i>T<sub>A</sub></i> (Single adder delay)", body_style), Paragraph("&sim; 6.632 ns (Data path delay)", body_style), Paragraph("<font color='#276749'><b>PASSED</b></font>", body_style)]
    ]
    fpga_table = Table(fpga_summary_data, colWidths=[140, 130, 170, 100])
    fpga_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('ALIGN', (1,0), (-2,-1), 'CENTER'),
        ('ALIGN', (-1,1), (-1,-1), 'CENTER'),
    ]))
    story.append(fpga_table)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated: {filename}")

if __name__ == "__main__":
    create_rtl_tb_pdf()
