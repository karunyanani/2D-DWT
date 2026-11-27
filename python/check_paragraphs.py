import docx

doc = docx.Document('Final_Year_Project_Report_Batch19_Comprehensive.docx')
print('Total paragraphs:', len(doc.paragraphs))

for i, p in enumerate(doc.paragraphs):
    txt = p.text.strip()
    xml = p._p.xml
    is_break = 'type="page"' in xml or 'w:br' in xml
    if any(h in txt.upper() for h in ['CERTIFICATE', 'DECLARATION', 'ACKNOWLEDGEMENT', 'TABLE OF CONTENTS', 'INDEX', 'ABSTRACT', 'SECTION I:', 'SECTION II:', 'SECTION III:', 'SECTION IV:', 'SECTION V:', 'SECTION VI:', 'SECTION VII:', 'SECTION VIII:', 'REFERENCES']):
        print(f'P{i:03d} [Break={is_break}]: {txt[:70]}')
