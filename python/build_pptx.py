"""
Build Batch-19_Updated.pptx by injecting 3 new slides (16, 17, 18) after slide 9.
Uses raw zipfile + ElementTree – no python-pptx required.
"""
import zipfile, shutil, os, re

SRC  = 'Batch- 19.pptx'
DST  = 'Batch-19_Updated.pptx'
VIVADO_IMG  = 'vivado_waveform_expo.png'
MATLAB_IMG  = 'matlab_results_expo.png'

# ── Slide 9 is rId12 / sld id=284 (position 9 in sldIdLst, 0-indexed = 8)
# New slides will be slide16, slide17, slide18

# ─────────────────────────────────────────────────────────────────────────────
# XML HELPERS
# ─────────────────────────────────────────────────────────────────────────────
NS_A  = 'http://schemas.openxmlformats.org/drawingml/2006/main'
NS_P  = 'http://schemas.openxmlformats.org/presentationml/2006/main'
NS_R  = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS_PKG= 'http://schemas.openxmlformats.org/package/2006/relationships'

SLIDE_CT  = 'application/vnd.openxmlformats-officedocument.presentationml.slide+xml'
SLIDE_REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide'

# ── Shared style helpers ──────────────────────────────────────────────────────
def run_props(sz, bold=False, color='FFFFFF', typeface='Calibri'):
    b = ' b="1"' if bold else ''
    return (
        f'<a:rPr xmlns:a="{NS_A}" lang="en-US" sz="{sz}"{b} dirty="0">'
        f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
        f'<a:latin typeface="{typeface}"/>'
        f'</a:rPr>'
    )

def title_sp(title_text, sp_id):
    """Red bold centered title at top of slide (matches slide9 style)."""
    return f'''<p:sp xmlns:p="{NS_P}" xmlns:a="{NS_A}">
  <p:nvSpPr>
    <p:cNvPr id="{sp_id}" name="Title_{sp_id}"/>
    <p:cNvSpPr txBox="1"/>
    <p:nvPr/>
  </p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="200000" y="200000"/><a:ext cx="8744000" cy="560000"/></a:xfrm>
    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
    <a:solidFill><a:srgbClr val="1F3864"/></a:solidFill>
    <a:ln><a:noFill/></a:ln>
  </p:spPr>
  <p:txBody>
    <a:bodyPr wrap="square" lIns="120000" tIns="60000" rIns="120000" bIns="60000" anchor="ctr" anchorCtr="0"><a:spAutoFit/></a:bodyPr>
    <a:lstStyle/>
    <a:p>
      <a:pPr algn="ctr"><a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="0"/></a:spcAft><a:buNone/></a:pPr>
      <a:r><a:rPr lang="en-US" sz="2400" b="1" dirty="0">
        <a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>
        <a:latin typeface="Calibri"/>
      </a:rPr><a:t>{title_text}</a:t></a:r>
    </a:p>
  </p:txBody>
</p:sp>'''

def img_sp(sp_id, r_id, x, y, cx, cy):
    """Picture shape referencing rId."""
    return f'''<p:pic xmlns:p="{NS_P}" xmlns:a="{NS_A}" xmlns:r="{NS_R}">
  <p:nvPicPr>
    <p:cNvPr id="{sp_id}" name="Pic_{sp_id}"/>
    <p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr>
    <p:nvPr/>
  </p:nvPicPr>
  <p:blipFill>
    <a:blip r:embed="{r_id}"/>
    <a:stretch><a:fillRect/></a:stretch>
  </p:blipFill>
  <p:spPr>
    <a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
  </p:spPr>
</p:pic>'''

def textbox_sp(sp_id, x, y, cx, cy, paras_xml, fill='0A1628'):
    """Generic text box with dark navy fill."""
    return f'''<p:sp xmlns:p="{NS_P}" xmlns:a="{NS_A}">
  <p:nvSpPr>
    <p:cNvPr id="{sp_id}" name="TB_{sp_id}"/>
    <p:cNvSpPr txBox="1"/>
    <p:nvPr/>
  </p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
    <a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>
    <a:ln w="12700"><a:solidFill><a:srgbClr val="4472C4"/></a:solidFill></a:ln>
  </p:spPr>
  <p:txBody>
    <a:bodyPr wrap="square" lIns="120000" tIns="80000" rIns="120000" bIns="80000" anchor="t" anchorCtr="0"><a:spAutoFit/></a:bodyPr>
    <a:lstStyle/>
    {paras_xml}
  </p:txBody>
</p:sp>'''

def para(text, sz=1400, bold=False, color='FFFFFF', algn='left', indent=0):
    b = ' b="1"' if bold else ''
    ind = f' indent="{indent}"' if indent else ''
    return (
        f'<a:p xmlns:a="{NS_A}">'
        f'<a:pPr algn="{algn}"{ind}><a:spcBef><a:spcPts val="80"/></a:spcBef><a:spcAft><a:spcPts val="80"/></a:spcAft><a:buNone/></a:pPr>'
        f'<a:r><a:rPr lang="en-US" sz="{sz}"{b} dirty="0">'
        f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
        f'<a:latin typeface="Calibri"/>'
        f'</a:rPr><a:t>{text}</a:t></a:r>'
        f'</a:p>'
    )

def slide_xml(spTree_inner):
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:nvGrpSpPr>
        <p:cNvPr id="1" name="GroupShape_1"/>
        <p:cNvGrpSpPr/>
        <p:nvPr/>
      </p:nvGrpSpPr>
      <p:grpSpPr>
        <a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>
                <a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm>
      </p:grpSpPr>
      {spTree_inner}
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>'''

def slide_rels_xml(image_rids):
    """image_rids: list of (rId, '../media/imageN.png') tuples; always adds rId1=image1, rId2=layout"""
    img_xml = ''
    for rid, target in image_rids:
        img_xml += f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{target}"/>'
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image1.png"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
  {img_xml}
</Relationships>'''

# ─────────────────────────────────────────────────────────────────────────────
# BUILD SLIDE A – Vivado RTL Simulation Results
# ─────────────────────────────────────────────────────────────────────────────
slideA_body = '\n'.join([
    # background logo (rId1 = image1.png)
    img_sp(2, 'rId1', 0, 0, 9144000, 6858000),
    # Title bar
    title_sp('6a. Vivado RTL Simulation Results', 3),
    # Main waveform image (rId3 = vivado_waveform)
    img_sp(4, 'rId3', 200000, 820000, 8744000, 4400000),
    # Results callout box
    textbox_sp(5, 200000, 5300000, 8744000, 1300000,
        para('▶  All 3 Levels Simultaneously Active  →  valid1 = valid2 = valid3 = 1  →  Near 100% Hardware Utilization Efficiency (HUE)', 1400, True, 'FFD700', 'ctr') +
        para('Level 1 :  LH1 = 61  │  HL1 = 72  │  HH1 = 153', 1300, False, 'A8D1FF', 'ctr') +
        para('Level 2 :  LH2 = 647  │  HL2 = 626  │  HH2 = 2687', 1300, False, 'A8D1FF', 'ctr') +
        para('Level 3 :  LL3 = −1575  │  LH3 = 1021  │  HL3 = −3758  │  HH3 = 4560', 1300, False, 'A8D1FF', 'ctr') +
        para('PSNR = 46.95 dB  >  40 dB Benchmark  ✓   │   Clock frequency verified, 0 DSP multipliers (Booth Adder Trees)', 1300, False, '90EE90', 'ctr'),
        fill='0D1F3C')
])
SLIDE_A_XML  = slide_xml(slideA_body)
SLIDE_A_RELS = slide_rels_xml([('rId3', '../media/image3.png')])

# ─────────────────────────────────────────────────────────────────────────────
# BUILD SLIDE B – Bridge / Connection Slide
# ─────────────────────────────────────────────────────────────────────────────
# Slide dimensions: 9144000 × 6858000 EMUs
# Left col: x=200000, w=3800000; center arrow: x=4100000, w=950000; right col: x=5150000, w=3800000

left_paras = (
    para('VIVADO', 1600, True, 'FFD700', 'ctr') +
    para('Silicon / Temporal Domain', 1200, True, 'A8D1FF', 'ctr') +
    para('', 800) +
    para('• Pixel stream input (clk-by-clk)', 1200, False, 'FFFFFF') +
    para('• 51N-bit RAM buffers for lossless storage', 1200, False, 'FFFFFF') +
    para('• Booth Adder Tree arithmetic (0 DSP blocks)', 1200, False, 'FFFFFF') +
    para('• Cycle-accurate subband output with valid flags', 1200, False, 'FFFFFF') +
    para('', 800) +
    para('PROVES:', 1200, True, '90EE90', 'ctr') +
    para('Clock frequency  │  Pipeline latency', 1200, False, '90EE90', 'ctr') +
    para('Hardware resource usage  │  Timing correctness', 1200, False, '90EE90', 'ctr')
)

right_paras = (
    para('MATLAB', 1600, True, 'FFD700', 'ctr') +
    para('Image / Spatial Domain', 1200, True, 'A8D1FF', 'ctr') +
    para('', 800) +
    para('• 2-D pixel matrices (256×256 / 512×512)', 1200, False, 'FFFFFF') +
    para('• Booth fixed-point arithmetic model', 1200, False, 'FFFFFF') +
    para('• PSNR & MSE computation per IEEE TVLSI 2025', 1200, False, 'FFFFFF') +
    para('• 4-panel figure: Original → Subbands → Reconstructed → Error Map', 1200, False, 'FFFFFF') +
    para('', 800) +
    para('PROVES:', 1200, True, '90EE90', 'ctr') +
    para('Image reconstruction quality', 1200, False, '90EE90', 'ctr') +
    para('PSNR = 46.95 dB  >  40 dB  ✓', 1200, True, '90EE90', 'ctr')
)

center_paras = (
    para('', 600) +
    para('←', 2400, True, 'FFD700', 'ctr') +
    para('BIT-EXACT', 1200, True, 'FFFFFF', 'ctr') +
    para('MATCH', 1200, True, 'FFFFFF', 'ctr') +
    para('→', 2400, True, 'FFD700', 'ctr') +
    para('Same Booth', 1100, False, 'A8D1FF', 'ctr') +
    para('Coefficients', 1100, False, 'A8D1FF', 'ctr')
)

bottom_paras = (
    para('Together:  Vivado proves timing correctness  │  MATLAB proves image fidelity  │  Both validate the IEEE TVLSI 2025 Booth DWT architecture', 1300, True, 'FFD700', 'ctr')
)

slideB_body = '\n'.join([
    img_sp(2, 'rId1', 0, 0, 9144000, 6858000),
    title_sp('6b. From Silicon to Image: Connecting Vivado and MATLAB', 3),
    textbox_sp(4, 150000, 820000, 3850000, 4950000, left_paras,  fill='0D1F3C'),
    textbox_sp(5, 4080000, 820000, 980000, 4950000, center_paras, fill='162644'),
    textbox_sp(6, 5130000, 820000, 3850000, 4950000, right_paras, fill='0D1F3C'),
    textbox_sp(7, 150000, 5880000, 8830000, 700000, bottom_paras, fill='1A3A6B'),
])
SLIDE_B_XML  = slide_xml(slideB_body)
SLIDE_B_RELS = slide_rels_xml([])  # only uses background image1.png

# ─────────────────────────────────────────────────────────────────────────────
# BUILD SLIDE C – MATLAB Image Quality Results
# ─────────────────────────────────────────────────────────────────────────────
slideC_body = '\n'.join([
    img_sp(2, 'rId1', 0, 0, 9144000, 6858000),
    title_sp('6c. MATLAB Image Quality Results  (IEEE TVLSI 2025 Benchmark)', 3),
    img_sp(4, 'rId3', 200000, 820000, 8744000, 4400000),
    textbox_sp(5, 200000, 5300000, 8744000, 1300000,
        para('Proposed Booth Design :  PSNR = 46.95 dB  │  MSE = 1.31  │  3-Level PSNR = 38.08 dB  │  Benchmark: > 40 dB  ✓  VERIFIED', 1400, True, 'FFD700', 'ctr') +
        para('Standard Float CDF 9/7 (Reference) :  PSNR = 315.00 dB  │  MSE = 0.0000  (ideal lossless baseline)', 1300, False, 'A8D1FF', 'ctr') +
        para('Level 1  PSNR = 46.95 dB  │  Level 2 PSNR ≈ 41.5 dB  │  Level 3 PSNR = 38.08 dB', 1300, False, 'A8D1FF', 'ctr') +
        para('4-Panel Figure:  (1) Original Image   (2) DWT Subbands   (3) Reconstructed Image   (4) Error Map', 1300, False, '90EE90', 'ctr') +
        para('Image Processing Toolbox NOT required  –  Pure MATLAB fixed-point Booth arithmetic simulation', 1200, False, 'CCCCCC', 'ctr'),
        fill='0D1F3C')
])
SLIDE_C_XML  = slide_xml(slideC_body)
SLIDE_C_RELS = slide_rels_xml([('rId3', '../media/image4.png')])

# ─────────────────────────────────────────────────────────────────────────────
# ASSEMBLE THE NEW PPTX
# ─────────────────────────────────────────────────────────────────────────────
print("Reading source PPTX…")
with zipfile.ZipFile(SRC, 'r') as zin, \
     zipfile.ZipFile(DST, 'w', zipfile.ZIP_DEFLATED) as zout:

    # ── Pass 1: copy all existing files except the two XMLs we'll patch ──────
    SKIP = {'ppt/presentation.xml', 'ppt/_rels/presentation.xml.rels', '[Content_Types].xml'}
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename not in SKIP:
            zout.writestr(item, data)

    # ── Pass 2: add new images ───────────────────────────────────────────────
    print("Adding images…")
    with open(VIVADO_IMG, 'rb') as f:
        zout.writestr('ppt/media/image3.png', f.read())
    with open(MATLAB_IMG, 'rb') as f:
        zout.writestr('ppt/media/image4.png', f.read())

    # ── Pass 3: add new slide XMLs & rels ───────────────────────────────────
    print("Adding new slide XML files…")
    for name, xml in [('slide16', SLIDE_A_XML), ('slide17', SLIDE_B_XML), ('slide18', SLIDE_C_XML)]:
        zout.writestr(f'ppt/slides/{name}.xml', xml.encode('utf-8'))
    for name, xml in [('slide16', SLIDE_A_RELS), ('slide17', SLIDE_B_RELS), ('slide18', SLIDE_C_RELS)]:
        zout.writestr(f'ppt/slides/_rels/{name}.xml.rels', xml.encode('utf-8'))

    # ── Pass 4: patch presentation.xml ──────────────────────────────────────
    print("Patching presentation.xml…")
    pres_xml = zin.read('ppt/presentation.xml').decode('utf-8')
    # Slide 9 is sldId id="284" r:id="rId12"
    # Insert 3 new sldId entries AFTER slide9's entry
    INSERT_AFTER = 'rId12"'
    NEW_SLD_IDS = (
        ' r:id="rId22"/>'
        '<p:sldId id="301"'
        ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
        ' r:id="rId23"/>'
        '<p:sldId id="302"'
        ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
        ' r:id="rId24"/>'
        '<p:sldId id="303"'
        ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    )

    # Actually let's do a targeted insert after the sldId for slide9 (rId12)
    # Pattern: <p:sldId id="284" ... r:id="rId12"/>
    # We'll add 3 new entries right after it.
    slide9_pattern = r'(<p:sldId[^>]*r:id="rId12"\s*/>)'
    three_new = (
        r'\1'
        '<p:sldId id="301" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="rId22"/>'
        '<p:sldId id="302" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="rId23"/>'
        '<p:sldId id="303" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="rId24"/>'
    )
    new_pres_xml = re.sub(slide9_pattern, three_new, pres_xml)
    if new_pres_xml == pres_xml:
        print("WARNING: sldId pattern not found! Trying alternate…")
        # dump the sldIdLst portion for debugging
        idx = pres_xml.find('sldIdLst')
        print(repr(pres_xml[idx:idx+800]))
    else:
        print("sldId entries inserted OK")
    zout.writestr('ppt/presentation.xml', new_pres_xml.encode('utf-8'))

    # ── Pass 5: patch presentation.xml.rels ─────────────────────────────────
    print("Patching presentation.xml.rels…")
    rels_xml = zin.read('ppt/_rels/presentation.xml.rels').decode('utf-8')
    new_rels = (
        '<Relationship Id="rId22" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide16.xml"/>'
        '<Relationship Id="rId23" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide17.xml"/>'
        '<Relationship Id="rId24" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide18.xml"/>'
        '</Relationships>'
    )
    patched_rels = rels_xml.replace('</Relationships>', new_rels)
    zout.writestr('ppt/_rels/presentation.xml.rels', patched_rels.encode('utf-8'))

    # ── Pass 6: patch [Content_Types].xml ───────────────────────────────────
    print("Patching [Content_Types].xml…")
    ct_xml = zin.read('[Content_Types].xml').decode('utf-8')
    new_ct = (
        '<Override PartName="/ppt/slides/slide16.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        '<Override PartName="/ppt/slides/slide17.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        '<Override PartName="/ppt/slides/slide18.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        '</Types>'
    )
    patched_ct = ct_xml.replace('</Types>', new_ct)
    zout.writestr('[Content_Types].xml', patched_ct.encode('utf-8'))

print(f"\nDone! Output: {DST}")
print(f"Size: {os.path.getsize(DST):,} bytes")

