with open('python/generate_comprehensive_report.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'SECTION ' in l or 'I.  INTRODUCTION' in l or 'II.  LITERATURE' in l or 'III.  MATHEMATICAL' in l or 'IV.  PROPOSED' in l or 'V.  VERIFICATION' in l or 'VI.  FPGA' in l or 'VII.  THROUGHPUT' in l or 'VIII.  CONCLUSION' in l:
        print(f"{i+1}: {l.strip()[:100]}")
