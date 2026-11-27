import os
import re

# Read original generate_comprehensive_report.py
with open('python/generate_comprehensive_report.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's see the replacement for PAGE 5 (TOC)
# In generate_comprehensive_report.py:
# From "# PAGE 5: TABLE OF CONTENTS" up to "p_end_toc = ... parts.append(p_end_toc)"
old_toc_pattern = r'# =+\s+# PAGE 5: TABLE OF CONTENTS & LIST OF TABLES / FIGURES\s+# =+.*?p_end_toc = f\"\"\"<w:p>\{sect_pr_toc\(\)\}</w:p>\"\"\"\s+parts\.append\(p_end_toc\)'

new_toc_code = '''# =========================================================================
    # PAGE 5: INDEX (FORMAL 3-COLUMN STRUCTURED TABLE)
    # =========================================================================
    parts.append(w_p(w_r("INDEX", bold=True, size=28, color="2C5292"), align="center", space_before=100, space_after=150))
    parts.append(build_index_table())
    parts.append(f"""<w:p>{sect_pr_index()}</w:p>""")

    # =========================================================================
    # PAGE 6: LIST OF TABLES & LIST OF FIGURES
    # =========================================================================
    parts.append(w_p(w_r("LIST OF TABLES", bold=True, size=24, color="2C5292"), align="center", space_before=100, space_after=120))
    parts.append(build_list_of_tables_table())
    parts.append(w_p(w_r("LIST OF FIGURES", bold=True, size=24, color="2C5292"), align="center", space_before=160, space_after=120))
    parts.append(build_list_of_figures_table())
    parts.append(f"""<w:p>{sect_pr_lists()}</w:p>""")'''

m = re.search(old_toc_pattern, text, re.DOTALL)
if m:
    print("Found old TOC block of length:", len(m.group(0)))
else:
    print("WARNING: Old TOC block regex not matched directly!")
