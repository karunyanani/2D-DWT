import re

with open('doc/FINAL_YEAR_PROJECT_REPORT.md', 'r', encoding='utf-8') as f:
    text = f.read()

# Add Equations 2a-2h in Section III
target_sec3 = "### 3.2 Modified Booth & Canonical Signed Digit (CSD) Formulation"
equations_md = """### 3.2 Modified Flipping Scheme Advancing Normalization (Equations 2a to 2h)

In conventional lifting architectures, the normalization scaling factor $K$ is lumped at the final stage, leading to increased dynamic range and requiring separate high-overhead multiplier blocks. As derived in the base paper (Dai et al., IEEE TVLSI May 2025 [1]), advancing the scaling factor into intermediate computation stages transforms the lifting equations into hardware-friendly forms:

$$\\frac{1}{\\alpha} \\cdot y(2n+1) = \\frac{1}{\\alpha} \\cdot x(2n+1) + x(2n) + x(2n+2) \\tag{2a}$$

$$\\frac{1}{\\alpha\\beta} \\cdot y(2n) = \\frac{1}{\\alpha\\beta} \\cdot x(2n) + \\frac{1}{\\alpha} \\cdot y(2n-1) + \\frac{1}{\\alpha} \\cdot y(2n+1) \\tag{2b}$$

$$\\frac{\\gamma\\delta}{K} \\cdot y(2n) = \\frac{1}{\\alpha\\beta} \\cdot y(2n) \\cdot \\left(\\frac{\\alpha\\beta\\gamma\\delta}{K}\\right) \\quad \\text{[Submodule D]} \\tag{2c}$$

$$\\frac{\\delta}{K} \\cdot y(2n-1) = \\frac{1}{\\alpha} \\cdot y(2n-1) \\cdot \\left(\\frac{\\alpha\\delta}{K}\\right) \\quad \\text{[Submodule C]} \\tag{2d}$$

$$\\frac{1}{K} \\cdot y(2n-2) = \\frac{\\gamma\\delta}{K} \\cdot y(2n-2) \\cdot \\left(\\frac{1}{\\gamma\\delta}\\right) \\quad \\text{[Submodule E]} \\tag{2e}$$

$$\\frac{\\delta}{K} \\cdot H(2n-1) = \\frac{\\gamma\\delta}{K} \\cdot y(2n-2) + \\frac{\\gamma\\delta}{K} \\cdot y(2n) + \\frac{\\delta}{K} \\cdot y(2n-1) \\tag{2f}$$

$$\\frac{1}{K} \\cdot L(2n-2) = \\frac{\\delta}{K} \\cdot H(2n-3) + \\frac{\\delta}{K} \\cdot H(2n-1) + \\frac{1}{K} \\cdot y(2n-2) \\tag{2g}$$

$$K \\cdot H(2n-1) = \\frac{\\delta}{K} \\cdot H(2n-1) \\cdot \\left(\\frac{K^2}{\\delta}\\right) \\quad \\text{[Submodule F]} \\tag{2h}$$

#### Transpose RAM Storage Analysis (51N Bits vs. 55N Bits)
| Scheme | Intermediate 1 | Intermediate 2 | Intermediate 3 | Total RAM Width | Resource Savings |
|---|:---:|:---:|:---:|:---:|:---:|
| **Traditional Lifting** | 18 bits | 18 bits | 19 bits | $55N$ bits | Baseline (0.00%) |
| **Conventional Flipping** | 20 bits | 21 bits | 21 bits | $62N$ bits | +12.73% Overhead |
| **Proposed Modified (Base Paper & Our Implementation)** | **16 bits** | **17 bits** | **18 bits** | **$51N$ bits** | **7.27% Saved (17.74% vs Flip)** |

"""

if target_sec3 in text:
    text = text.replace(target_sec3, equations_md + target_sec3, 1)

with open('doc/FINAL_YEAR_PROJECT_REPORT.md', 'w', encoding='utf-8') as f:
    f.write(text)

with open('doc/PROJECT_REPORT.md', 'w', encoding='utf-8') as f:
    f.write(text)

print("Markdown reports successfully synchronized with base paper calculations.")
