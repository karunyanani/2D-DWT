# An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT

**Final Year B.E. Project | Batch 19**  
**Department of Electronics and Communication Engineering**  
**Vasavi College of Engineering (Autonomous), Hyderabad**  
*(Accredited by NAAC with 'A++' Grade | Affiliated to Osmania University)*  

### Project Team (Batch 19):
- **MUKKU KARUNYA REDDY** — `1602-23-735-017`
- **VINAY AGARWAL** — `1602-23-735-059`
- **SARASWATHIBATLA VIVEK** — `1602-23-735-064`

### Internal Guides & Department Head:
- **Project Guides:** Dr. A. Srilakshmi (Associate Professor) & Ms. K.R. Deepthi (Assistant Professor)
- **Head of the Department:** Dr. E. Sreenivasa Rao (Professor & HOD, ECE)

Based on the research paper:  
> *"An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT"*  
> **IEEE Transactions on Very Large Scale Integration (VLSI) Systems**, Vol. 33, No. 5, May 2025.

---

## 📌 Project Overview

The Discrete Wavelet Transform (DWT) is a foundational algorithm in contemporary image and video compression standards (JPEG 2000, medical imaging, high-resolution surveillance, and aerospace telemetry). Conventional 2-D DWT architectures face severe hardware bottlenecks:
1. **High Hardware Complexity:** Heavy reliance on power- and area-hungry embedded DSP multipliers.
2. **Large On-Chip Memory:** Requiring hundreds of lines of buffer RAM to perform matrix transposition between horizontal and vertical filtering stages.

This project implements the state-of-the-art **IEEE TVLSI 2025** architecture featuring:
- **Multiplierless Arithmetic:** Canonical Signed Digit (CSD) / modified Booth multiplier submodules requiring **0 DSP slices** (pure adder/shifter logic with relative error < 0.18%).
- **Ultra-Compact Line Buffers:** Shared row-column transposition memory requiring only **$51N$ bits** (where $N$ is image width) packed into dual-port memory.
- **High Throughput:** Fully pipelined 1D/2D filter units with a critical path delay ($CPD$) bounded by a single adder delay ($T_a$).
- **3-Level Pyramidal Decomposition:** Full critically sampled multi-level cascade supporting progressive image transmission with PSNR $> 46\text{ dB}$.

---

## 📁 Repository Structure

```
final-year-prj/
├── rtl/                          # Fully synthesizable Verilog-2001 source files
│   ├── adu.v                     # Antisymmetric Data Unit (boundary extension)
│   ├── booth_submodules.v        # Multiplierless Booth constant multipliers A-F
│   ├── filter_computation_module.v # Pipelined 1-D DWT lifting computation unit
│   ├── line_buffer_ram.v         # 51N-bit packed dual-port line buffer memory
│   ├── transpose_module.v        # Ping-pong matrix transposition memory
│   ├── dwt_2d_level1.v           # Level-1 2-D DWT engine (LL1, LH1, HL1, HH1)
│   ├── dwt_2d_top_3level.v       # Complete 3-level pyramidal DWT cascade
│   ├── idwt_submodules.v         # Inverse DWT reconstruction submodules
│   └── idwt_2d_top.v             # Complete 2-D Inverse DWT reconstruction
│
├── tb/                           # Self-checking Verilog testbenches
│   ├── tb_dwt_2d_level1.v        # Testbench for Level-1 DWT
│   ├── tb_dwt_2d_3level.v        # Testbench for 3-Level pyramidal DWT cascade
│   └── tb_booth_submodules.v     # Unit testbench for Booth multipliers
│
├── vivado_project/               # Xilinx Vivado 2018.2 Project files
│   ├── DWT_2D_VLSI_Project.xpr   # Vivado project configuration
│   ├── dwt_constraints.xdc       # Timing constraints (Basys 3 100 MHz / 232 MHz Fmax)
│   └── ...                       # Synthesis and implementation runs
│
├── python/                       # Python reference models, test suite & scripts
│   ├── gold_cdf97_model.py       # Bit-accurate floating & fixed-point CDF 9/7 model
│   ├── compare_models.py         # PSNR/MSE comparison across test images
│   ├── create_benchmark_dataset.py # Standard benchmark test image generator
│   ├── test_3level_cascade.py    # Cycle-accurate 3-level verification script
│   ├── generate_comprehensive_report.py # 18-page comprehensive report generator
│   └── build_pptx.py             # Seminar presentation generator script
│
├── matlab/                       # Golden bit-true MATLAB simulation environment
│   ├── run_all_evaluations.m     # Master evaluation script across all test cases
│   ├── dwt2d_cdf97_gold.m        # 2D DWT floating-point golden model
│   ├── dwt2d_booth_approx.m      # Bit-true Booth approximation model
│   └── images/                   # Sample benchmark images
│
├── doc/                          # Documentation, reports, and figures
│   ├── Final_Year_Project_Report_Batch19_Comprehensive.docx # Master 18-page Word report
│   ├── FINAL_YEAR_PROJECT_REPORT.md # Markdown version of the final project report
│   ├── PROJECT_REPORT.md         # Synchronized comprehensive report
│   ├── cameraman_3level_dwt_subbands.jpg # Fig 1: Cameraman 3-level DWT subbands
│   ├── vivado_waveform_expo.png  # Fig 2: Vivado behavioral waveform bursts
│   ├── benchmark_gallery.png     # Fig 3: 5-image visual reconstruction gallery
│   ├── dwt_comparison_results.png# Fig 4: PSNR quality comparison curves
│   ├── vivado_device_floorplan.jpg# Fig 5: Basys 3 placed logic floorplan
│   ├── vivado_timing_summary_met.jpg # Fig 6: Timing summary (WNS = +3.368 ns)
│   └── vivado_utilization_chart.png # Fig 7: Resource utilization & power dashboard
│
├── Final_Year_Project_Report_Batch19_Comprehensive.docx # Root Word Report (Batch 19)
├── Final_Year_Project_Report_Batch19_Updated.docx       # Synchronized Word Report
├── Final_Year_Project_Report_Batch19.docx               # Primary Word Report
├── Batch-19_Updated.pptx         # Official 18-slide presentation deck
├── test_rtl_behavioral.py        # Automated 7-test Python verification suite
├── create_vivado_project.tcl     # Script to recreate Vivado project from scratch
└── open_vivado.bat               # One-click batch launcher for Vivado
```

---

## 📊 Post-Route Physical Implementation Results (Xilinx Vivado 2018.2)

Target 1: **Digilent Basys 3** (`xc7a35tcpg236-1`, 28nm Artix-7)  
Target 2: **Xilinx Artix-7 100T** (`xc7a100tcsg324-1`)

| Parameter | IEEE TVLSI 2025 Paper | Our Basys 3 (`xc7a35t-1`) | Our Artix-7 (`xc7a100t-1`) | Evaluation Status |
|---|:---:|:---:|:---:|:---:|
| **Target Technology** | 28nm CMOS / Artix-7 | 28nm Artix-7 (`xc7a35t-1`) | 28nm Artix-7 (`xc7a100t-1`) | Exact Hardware Match |
| **DSP Slices** | **0** | **0 (0.00%)** | **0 (0.00%)** | **100% Multiplierless** |
| **Block RAM (BRAM)** | **0** | **1 tile (2.00%)** | **1 tile (0.74%)** | Ultra-Low Memory Overhead |
| **Slice LUTs** | ~2,100 | **1,978 (9.51%)** | **1,980 (3.12%)** | **Area-Efficient** |
| **Slice Registers (FFs)**| ~3,800 | **3,700 (8.89%)** | **3,700 (2.92%)** | Low register overhead |
| **Max Clock Frequency ($F_{\max}$)** | ~220–250 MHz | **232.4 MHz** ($CPD = 4.30\text{ ns}$) | **239.4 MHz** ($CPD = 4.18\text{ ns}$) | Exceeds real-time video spec |
| **Worst Setup Slack (at 100 MHz)** | N/A | **+3.368 ns** | **+3.512 ns** | **100% Timing Closure** |
| **Worst Hold Slack (WHS)** | Positive | **+0.023 ns** | **+0.045 ns** | **Zero hold violations** |
| **Total On-Chip Power** | ~350 mW | **159 mW (0.159 W)** | **182 mW (0.182 W)** | **Ultra Low-Power** |
| **Internal Memory Depth**| 51N bits | **51N bits** | **51N bits** | 50% RAM savings |
| **Throughput** | 1 sample / cycle | **1 sample / cycle** | **1 sample / cycle** | Continuous streaming |

---

## 🖼️ Verification & Hardware Visual Gallery

1. **Fig. 1: 3-Level 2-D DWT Pyramidal Decomposition on Cameraman (512×512)**  
   [`doc/cameraman_3level_dwt_subbands.jpg`](doc/cameraman_3level_dwt_subbands.jpg)
2. **Fig. 2: Cycle-Accurate Vivado Behavioral Waveforms**  
   [`vivado_waveform_expo.png`](vivado_waveform_expo.png)
3. **Fig. 3: Visual Reconstruction Gallery across 5 Benchmark Images**  
   [`doc/benchmark_gallery.png`](doc/benchmark_gallery.png)
4. **Fig. 4: Quantitative Reconstruction PSNR & Error Comparison**  
   [`doc/dwt_comparison_results.png`](doc/dwt_comparison_results.png)
5. **Fig. 5: Vivado Implemented Device Floorplan on Basys 3**  
   [`doc/vivado_device_floorplan.jpg`](doc/vivado_device_floorplan.jpg)
6. **Fig. 6: Vivado Design Timing Summary Report (WNS = +3.368 ns)**  
   [`doc/vivado_timing_summary_met.jpg`](doc/vivado_timing_summary_met.jpg)
7. **Fig. 7: Vivado Utilization & On-Chip Power Dashboard**  
   [`doc/vivado_utilization_chart.png`](doc/vivado_utilization_chart.png)

---

## 🚀 How to Run the Project

### 1. Run Automated 7-Test Python Verification Suite
```bash
python test_rtl_behavioral.py
```
*Executes all 7 behavioral tests (Booth multiplier accuracy, 1D filter lifting, Transpose memory, Level-1 2-D DWT, 3-level critically sampled output counts, MATLAB bit-exact match, and 51-bit RAM packing).*

### 2. Launch the Interactive Project Web Demo
```bash
streamlit run app.py
```
*Opens an interactive graphical browser dashboard to upload any image, visualize the multi-level subbands ($LL, LH, HL, HH$), inspect PSNR, and compare reconstructed images.*

### 3. Open in Xilinx Vivado GUI
- Double-click `open_vivado.bat` or open `vivado_project/DWT_2D_VLSI_Project.xpr` directly in Vivado.
- In the Flow Navigator, click **Open Implemented Design** to inspect the routed layout, timing summary, and power analysis reports.

### 4. Regenerate Comprehensive 18-Page Project Report
```bash
python python/generate_comprehensive_report.py
```
*Compiles the complete 18.4-page formal academic report with preliminary pages and IEEE Transactions format into `Final_Year_Project_Report_Batch19_Comprehensive.docx`.*
