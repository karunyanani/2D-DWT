with open('python/generate_comprehensive_report.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if l.strip().startswith('# =='):
        next_line = lines[i+1].strip() if i+1 < len(lines) else ""
        if next_line and not next_line.startswith('# ='):
            print(f"{i+1}: {next_line}")
