"""
================================================================================
Interactive Web Demo for Final Year B.E. Project Seminar
Title: Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT
Based on: IEEE Transactions on VLSI Systems (TVLSI 2025)
Department of ECE, Vasavi College of Engineering
================================================================================
"""

import streamlit as st
import numpy as np
import cv2
import os
import sys

# Add python directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))
from gold_cdf97_model import (forward_2d_dwt, inverse_2d_dwt,
                             forward_3level_2d_dwt, inverse_3level_2d_dwt,
                             calculate_psnr)

st.set_page_config(
    page_title="2-D DWT VLSI Architecture Demo",
    page_icon="⚡",
    layout="wide"
)

# Title & Header
st.title("⚡ Area-Efficient VLSI Architecture for High-Throughput 2-D DWT")
st.caption("Implementation of IEEE TVLSI 2025 Architecture | Department of ECE, Vasavi College of Engineering")

# Sidebar Controls
st.sidebar.header("🛠️ Configuration & Controls")

dataset_options = {
    "Aircraft Cargo Hold (Base Paper App)": "test_data/images/aircraft_cargo_hold.png",
    "Synthetic Lena (Portraits & Edges)": "test_data/images/synthetic_lena.png",
    "Barbara Textures (High Freq Lines)": "test_data/images/barbara_textures.png",
    "Peppers (Curved Shapes & Gradients)": "test_data/images/peppers_curved.png",
    "Cameraman (Sharp Geometric Edges)": "test_data/images/cameraman_edges.png"
}

selected_img_name = st.sidebar.selectbox("Select Test Image", list(dataset_options.keys()))
decomp_level = st.sidebar.radio("Decomposition Level", [1, 2, 3], index=0)
fixed_scale = st.sidebar.slider("Fixed-Point Scale Factor", min_value=32.0, max_value=256.0, value=128.0, step=32.0)

# Load selected image
img_path = dataset_options[selected_img_name]
if os.path.exists(img_path):
    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
else:
    # Fallback synthetic pattern
    x = np.linspace(0, 1, 512)
    y = np.linspace(0, 1, 512)
    xx, yy = np.meshgrid(x, y)
    img = np.clip(128.0 + 64.0*np.sin(8*np.pi*xx)*np.cos(6*np.pi*yy), 0, 255).astype(np.uint8)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Transform & Reconstruction", "⚖️ Hardware Benchmarks", "📐 Mathematical Derivations", "📁 Project Architecture"])

with tab1:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("🖼️ Original Image (512×512)")
        st.image(img, caption=f"{selected_img_name} (8-bit Grayscale)", use_container_width=True)

    with col2:
        st.subheader(f"✨ Reconstructed Image (Level {decomp_level} IDWT)")
        if decomp_level == 1:
            ll, lh, hl, hh = forward_2d_dwt(img, method='paper_fixed', fractional_scale=fixed_scale)
            rec = inverse_2d_dwt(ll, lh, hl, hh)
        elif decomp_level == 2:
            ll1, lh1, hl1, hh1 = forward_2d_dwt(img, method='paper_fixed', fractional_scale=fixed_scale)
            ll2, lh2, hl2, hh2 = forward_2d_dwt(ll1, method='paper_fixed', fractional_scale=fixed_scale)
            rec_ll1 = inverse_2d_dwt(ll2, lh2, hl2, hh2)
            rec = inverse_2d_dwt(rec_ll1, lh1, hl1, hh1)
        else: # Level 3
            coeffs = forward_3level_2d_dwt(img, method='paper_fixed', fractional_scale=fixed_scale)
            rec = inverse_3level_2d_dwt(coeffs)

        psnr_val, mse_val = calculate_psnr(img, rec)
        st.image(np.clip(rec, 0, 255).astype(np.uint8), 
                 caption=f"Reconstructed Output (PSNR = {psnr_val:.2f} dB, MSE = {mse_val:.4f})", 
                 use_container_width=True)

    # Metrics Display
    st.divider()
    mcol1, mcol2, mcol3, mcol4 = st.columns(4)
    mcol1.metric("Reconstruction PSNR", f"{psnr_val:.2f} dB", delta=f"{psnr_val - 40.0:+.2f} dB vs 40dB Benchmark")
    mcol2.metric("Mean Squared Error (MSE)", f"{mse_val:.4f}")
    mcol3.metric("Multipliers Used", "0", delta="100% Multiplierless", delta_color="normal")
    mcol4.metric("RAM Storage Bit-Width", "51N bits", delta="-17.74% vs Flipping")

    # Subbands Display
    st.subheader(f"🔍 Wavelet Subband Decomposition (Level {decomp_level})")
    if decomp_level == 1:
        top_row = np.hstack([ll, hl])
        bot_row = np.hstack([lh, hh])
        mosaic = np.vstack([top_row, bot_row])
        st.image(cv2.normalize(mosaic, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8), 
                 caption="Level 1 Subbands: [Top-Left: LL1 | Top-Right: HL1 | Bottom-Left: LH1 | Bottom-Right: HH1]",
                 use_container_width=True)
    elif decomp_level == 2:
        top_row2 = np.hstack([ll2, hl2])
        bot_row2 = np.hstack([lh2, hh2])
        mosaic2 = np.vstack([top_row2, bot_row2])
        st.image(cv2.normalize(mosaic2, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8),
                 caption="Level 2 Subbands: [Top-Left: LL2 | Top-Right: HL2 | Bottom-Left: LH2 | Bottom-Right: HH2]",
                 use_container_width=True)
    else:
        st.image(cv2.normalize(coeffs['LL3'], None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8),
                 caption=f"Level 3 Approximation Subband LL3 ({coeffs['LL3'].shape[0]}x{coeffs['LL3'].shape[1]})",
                 use_container_width=False, width=300)

with tab2:
    st.subheader("⚖️ Hardware Complexity & Resource Benchmark (512×512 Image)")
    st.markdown("""
    Comparison between existing literature and the proposed architecture based on **Table I, V, X, and XI** of the base paper:
    """)
    benchmark_data = {
        "Metric": [
            "Multipliers (NMUL)",
            "RAM Storage Bit-Width",
            "RAM Resource Savings",
            "Critical Path Delay (CPD)",
            "System Throughput",
            "Hardware Utilization (HUE)",
            "Max Clock Frequency (Fmax)",
            "Transistor Count Reduction",
            "Reconstructed PSNR (Level 1)"
        ],
        "Traditional Lifting": [
            "12 – 105",
            "55N bits",
            "Baseline",
            "Tm + 2Ta",
            "1 / (Tm + 2Ta)",
            "~50% (multilevel)",
            "~180 MHz",
            "Baseline",
            "> 40 dB"
        ],
        "Flipping Scheme [Huang 2004]": [
            "6 – 72",
            "62N bits",
            "-12.7% (larger)",
            "Tm",
            "1 / Tm",
            "~50%",
            "~240 MHz",
            "-15%",
            "> 40 dB"
        ],
        "Proposed VLSI Architecture": [
            "0 (MULTIPLIERLESS)",
            "51N bits",
            "17.74% saved vs Flipping",
            "Ta (Single Adder)",
            "2S / Ta (High Speed)",
            "~100% (Folded Level 2/3)",
            "> 320 MHz",
            "24.22% reduction",
            f"{psnr_val:.2f} dB (> 40 dB)"
        ]
    }
    st.table(benchmark_data)

with tab3:
    st.subheader("📐 Mathematical Formulations & Multiplierless Booth Decompositions")
    st.markdown("### 1. Modified Lifting Equations with Storage Optimization (Eq 2a–2h)")
    st.latex(r"\frac{1}{\alpha} y(2n+1) = \frac{1}{\alpha} x(2n+1) + x(2n) + x(2n+2) \quad (2a)")
    st.latex(r"\frac{1}{\alpha\beta} y(2n) = \frac{1}{\alpha\beta} x(2n) + \frac{1}{\alpha} y(2n-1) + \frac{1}{\alpha} y(2n+1) \quad (2b)")
    st.latex(r"\frac{\gamma\delta}{K} y(2n) = \frac{1}{\alpha\beta} y(2n) \times \frac{\alpha\beta\gamma\delta}{K} \quad (2c)")
    st.latex(r"\frac{\delta}{K} y(2n-1) = \frac{1}{\alpha} y(2n-1) \times \frac{\alpha\delta}{K} \quad (2d)")
    st.latex(r"\frac{1}{K} y(2n-2) = \frac{\gamma\delta}{K} y(2n-2) \times \frac{1}{\gamma\delta} \quad (2e)")
    st.latex(r"\frac{\delta}{K} H(2n-1) = \frac{\gamma\delta}{K} y(2n-2) + \frac{\gamma\delta}{K} y(2n) + \frac{\delta}{K} y(2n-1) \quad (2f)")
    st.latex(r"\frac{1}{K} L(2n-2) = \frac{\delta}{K} H(2n-3) + \frac{\delta}{K} H(2n-1) + \frac{1}{K} y(2n-2) \quad (2g)")
    st.latex(r"K H(2n-1) = \frac{\delta}{K} H(2n-1) \times \frac{K^2}{\delta} \quad (2h)")

    st.markdown("### 2. Multiplierless Booth 3-Adder Decompositions (Table III)")
    st.markdown("""
    Every multiplication is split into two stages of additions and hardwired shifts ($2^{-13}$ fractional scale):
    - **Submodule A ($1/\alpha \approx -5168$):** $-(2^2 + 1)2^{10} - 2^5 - 2^4$
    - **Submodule B ($1/\alpha\beta \approx 97408$):** $(2^1 + 1)2^{15} - 2^{10} + 2^7$
    - **Submodule C ($\alpha\delta/K \approx -4688$):** $-(2^3 + 1)2^9 - (2^2 + 1)2^4$
    - **Submodule D ($\alpha\beta\gamma\delta/K \approx 219$):** $2^8 - 2^5 - (2^2 + 1)$
    - **Submodule E ($1/\gamma\delta \approx 20928$):** $(2^2 + 1)2^{12} + 2^9 - 2^6$
    - **Submodule F ($K^2/\delta \approx 27904$):** $2^{15} - 2^{12} - 2^9 - 2^8$
    """)

with tab4:
    st.subheader("📁 RTL Module Hierarchy & Verification Flow")
    st.code("""
    c:/Users/KARUNYA/OneDrive/Desktop/final year prj/
    ├── rtl/
    │   ├── adu.v                     # Arithmetic Data Unit (Adder + DFF)
    │   ├── booth_submodules.v        # Multiplierless Submodules A to F (Table III)
    │   ├── line_buffer_ram.v         # 51-bit Synchronous Dual-Port RAM (Table I)
    │   ├── filter_computation_module.v # 1-D Column & Row Filter Engine (Eq 2a-2h)
    │   ├── transpose_module.v        # Ping-pong Block Transposition Memory
    │   ├── dwt_2d_level1.v           # Single-Level 2-D DWT Top
    │   ├── dwt_2d_top_3level.v       # Three-Level Folded 2-D DWT Top
    │   ├── idwt_submodules.v         # Inverse Booth Submodules (Table VI)
    │   └── idwt_2d_top.v             # 2-D IDWT Reconstruction Top
    ├── matlab/
    │   ├── dwt2_cdf97_ref.m          # Standard Float CDF 9/7 Reference
    │   ├── idwt2_cdf97_ref.m         # Standard Float IDWT Reference
    │   ├── dwt2_paper_fixed.m        # Fixed-point Proposed Algorithm
    │   ├── compare_and_evaluate.m    # Comparative Quality Analysis
    │   └── run_all_matlab.m          # Master MATLAB Execution Script
    ├── tb/
    │   ├── tb_booth_submodules.v     # Verilog Testbench for Booth Units
    │   ├── tb_dwt_2d_level1.v        # Verilog Testbench for Level 1 DWT
    │   ├── tb_dwt_2d_3level.v        # Verilog Testbench for 3-Level DWT
    │   └── verify_hardware_flow.py   # Turnkey Hardware Verification Suite
    └── syn/
        └── run_synth_vivado.tcl      # Vivado FPGA Synthesis Script
    """, language="text")

st.sidebar.divider()
st.sidebar.info("💡 Run locally using:\n`streamlit run app.py`")

