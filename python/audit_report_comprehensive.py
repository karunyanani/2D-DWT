import zipfile
import xml.etree.ElementTree as ET
import os
import re

def audit_docx(docx_path):
    print("=" * 70)
    print(f"AUDITING: {docx_path}")
    print("=" * 70)
    if not os.path.exists(docx_path):
        print(f"ERROR: File does not exist: {docx_path}")
        return

    size_kb = os.path.getsize(docx_path) / 1024
    print(f"File Size: {size_kb:.2f} KB")

    with zipfile.ZipFile(docx_path) as z:
        file_list = z.namelist()
        doc_xml = z.read('word/document.xml').decode('utf-8')
        rels_xml = z.read('word/_rels/document.xml.rels').decode('utf-8')

        print(f"Total files in docx archive: {len(file_list)}")
        print(f"document.xml length: {len(doc_xml):,} characters")

        # Namespaces
        ns = {
            'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
            'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
            'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'
        }

        root = ET.fromstring(doc_xml)
        rels_root = ET.fromstring(rels_xml)
        rel_map = {r.attrib['Id']: r.attrib['Target'] for r in rels_root}

        # 1. Paragraphs & Sections
        paragraphs = root.findall('.//w:p', ns)
        print(f"Paragraph count: {len(paragraphs)}")

        # Sections check
        sectPrs = root.findall('.//w:sectPr', ns)
        print(f"Section count (sectPr): {len(sectPrs)}")
        for idx, s in enumerate(sectPrs, 1):
            cols = s.findall('.//w:cols', ns)
            col_str = ""
            if cols:
                num = cols[0].attrib.get(f"{{{ns['w']}}}num", "1 (default)")
                space = cols[0].attrib.get(f"{{{ns['w']}}}space", "none")
                col_str = f"Cols: {num}, Space: {space}"
            type_tag = s.find('.//w:type', ns)
            type_str = type_tag.attrib.get(f"{{{ns['w']}}}val", "none") if type_tag is not None else "page (default)"
            print(f"  Section {idx}: type={type_str} | {col_str}")

        # 2. Text Content & Word Count
        all_text = "".join(root.itertext())
        words = re.findall(r'\b\w+\b', all_text)
        print(f"Estimated Word count: {len(words)}")
        est_pages = len(words) / 320.0
        print(f"Estimated Pages: {est_pages:.1f} pages (target: 15-20 pages)")

        # 3. Check Images & Drawings
        drawings = root.findall('.//w:drawing', ns)
        print(f"\nDrawing count in document: {len(drawings)}")
        blips = root.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
        embed_ids = [b.attrib.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed') for b in blips]
        print(f"Total Blip embeds found: {len(embed_ids)}")

        for idx, eid in enumerate(embed_ids, 1):
            target = rel_map.get(eid, 'UNKNOWN_TARGET')
            zip_target = 'word/' + target
            exists = zip_target in file_list
            fsize = len(z.read(zip_target)) if exists else 0
            status = "OK" if exists and fsize > 0 else "MISSING/EMPTY!"
            print(f"  [{idx}] Embed ID: {eid} -> {target} | In archive: {exists} ({fsize:,} bytes) [{status}]")

        # 4. Check Figure Captions
        print("\nFigure Captions Check:")
        fig_captions = re.findall(r'(Fig(?:ure)?\.?\s*\d+[^<\n\r]+)', all_text)
        for fc in fig_captions[:15]:
            print(f"  - {fc.strip()[:90]}")

        # 5. Check Tables
        tables = root.findall('.//w:tbl', ns)
        print(f"\nTotal Tables: {len(tables)}")
        tbl_captions = re.findall(r'(TABLE\s+[IVXLCDM]+[^<\n\r]+)', all_text)
        for tc in tbl_captions:
            print(f"  - {tc.strip()[:90]}")

        # 6. Check Crucial Entities & Metadata
        print("\nCrucial Metadata Presence:")
        checks = {
            "MUKKU KARUNYA REDDY (1602-23-735-017)": "1602-23-735-017" in all_text,
            "VINAY AGARWAL (1602-23-735-059)": "1602-23-735-059" in all_text,
            "SARASWATHIBATLA VIVEK (1602-23-735-064)": "1602-23-735-064" in all_text,
            "Dr. A. Srilakshmi": "Srilakshmi" in all_text,
            "Ms. K.R. Deepthi": "Deepthi" in all_text,
            "Dr. E. Sreenivasa Rao": "Sreenivasa Rao" in all_text,
            "Vasavi College of Engineering": "Vasavi College" in all_text,
            "Artix-7 xc7a35tcpg236-1": "xc7a35tcpg236-1" in all_text,
            "Zero DSP slices (0 DSP)": "0 DSP" in all_text or "DSP48E1" in all_text,
            "WNS +3.368 ns": "3.368" in all_text,
            "Power 159 mW (0.159 W)": "0.159" in all_text or "159 mW" in all_text,
            "1,978 LUTs": "1,978" in all_text or "1978" in all_text,
            "3,700 FFs": "3,700" in all_text or "3700" in all_text,
        }
        for k, v in checks.items():
            print(f"  {'[OK]' if v else '[FAIL]'} {k}")

        # 7. Check for Unresolved Placeholders
        placeholders = ['TODO', 'TBD', '[?]', 'FIXME', 'XXX', 'undefined', 'PLACEHOLDER']
        print("\nPlaceholder Scan:")
        found_any = False
        for p in placeholders:
            matches = [m.start() for m in re.finditer(re.escape(p), all_text, re.IGNORECASE)]
            if matches:
                found_any = True
                print(f"  WARNING: Detected placeholder '{p}' at {len(matches)} places!")
        if not found_any:
            print("  ✓ Zero unresolved placeholders detected!")

        # 8. References Count
        refs = re.findall(r'\[\d+\]', all_text)
        print(f"\nCitation/Reference markers found in text: {len(refs)} (highest citation: {max([int(x[1:-1]) for x in refs]) if refs else 0})")

        # 9. Check Section Headers
        print("\nMajor IEEE Section Headers:")
        sec_headers = re.findall(r'((?:I|II|III|IV|V|VI|VII|VIII)\.\s+[A-Z\s]{4,})', all_text)
        for sh in set(sec_headers):
            print(f"  - {sh.strip()}")

if __name__ == "__main__":
    audit_docx('Final_Year_Project_Report_Batch19_Comprehensive.docx')
