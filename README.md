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

## ⚡ Quick Start: Running the Cloned Repository

Clone the repository and choose any execution flow below:

```bash
git clone https://github.com/karunyanani/2D-DWT.git
cd 2D-DWT
```

### Option A: Launch Interactive Streamlit Web Demo (1-Click)
- **Windows:** Double-click `run_demo.bat` (or run in terminal):
  ```cmd
  pip install -r requirements.txt
  streamlit run app.py
  ```
- **Linux / macOS / WSL:** Run:
  ```bash
  chmod +x run_demo.sh
  ./run_demo.sh
  ```
*Opens an interactive graphical browser dashboard to upload any image, compute 3-level DWT subbands (LL, LH, HL, HH), inspect energy distributions, compute bit-true PSNR, and visualize reconstructed outputs in real time.*

---

### Option B: Run 7-Stage RTL Behavioral Test Suite (1-Click)
- **Windows:** Double-click `run_tests.bat` (or run in terminal):
  ```cmd
  python test_rtl_behavioral.py
  ```
*Executes all 7 behavioral tests without requiring Vivado (Booth arithmetic accuracy, 1D filter lifting, Transpose ping-pong memory, Level-1 2-D DWT, 3-level critically sampled output counts, MATLAB bit-exact match, and 51-bit RAM packing).*

---

### Option C: Run MATLAB Benchmark & Evaluation Suite
1. Launch **MATLAB**.
2. Set the working directory to `matlab/` (or add to path).
3. In the MATLAB Command Window, execute:
   ```matlab
   run_all_matlab
   ```
*Runs both `compare_and_evaluate.m` and `evaluate_multiple_images.m`, computing bit-true PSNR (>40 dB paper benchmark) and saving high-resolution 4-panel subband and error heatmaps.*

---

### Option D: Open & Synthesize in Xilinx Vivado (FPGA Hardware Flow)
- **Automatic GUI Launcher:** Double-click `open_vivado.bat` (automatically detects Vivado installation and configures project).
- **Direct Project Open:** Open `vivado_project/DWT_2D_VLSI_Project.xpr` in Vivado 2018.2 or newer.
- **TCL Headless Script:** In Vivado TCL console or terminal:
  ```cmd
  vivado -mode batch -source syn/run_synth_vivado.tcl
  ```
- **Recreate Project from Scratch:**
  ```cmd
  vivado -mode batch -source create_vivado_project.tcl
  ```

---

## 📌 Project Overview & Key Architectural Contributions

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
2D-DWT/
├── rtl/                                  # Synthesizable Verilog RTL (9 core hardware modules)
│   ├── dwt_2d_top_3level.v               # 3-level top pyramidal cascade
│   ├── dwt_2d_level1.v                   # Level 1 rotating line buffer & FCM coordinator
│   ├── filter_computation_module.v       # 1-D FCM implementing Eq. (2a)-(2h) & 51-bit RAM
│   ├── booth_submodules.v                # Multiplierless Booth Submodules A to F (0 DSP)
│   ├── transpose_module.v                # Ping-pong block transpose memory
│   ├── line_buffer_ram.v                 # 51-bit dual-port synchronous line buffer
│   ├── adu.v                             # Arithmetic Data Unit with folding logic
│   ├── idwt_2d_top.v                     # Synthesizable 2-D IDWT reconstruction
│   └── idwt_submodules.v                 # Table VI inverse Booth multiplier submodules
│
├── tb/                                   # Verilog Self-Checking Testbenches
│   ├── tb_dwt_2d_3level.v                # Top-level 3-level behavioral testbench
│   ├── tb_dwt_2d_level1.v                # Single-level verification testbench
│   ├── tb_booth_submodules.v             # Exhaustive mathematical stimulus testbench
│   └── verify_hardware_flow.py           # Automated simulation verification script
│
├── matlab/                               # Complete MATLAB Simulation & Benchmark Suite
│   ├── dwt2_paper_fixed.m                # Proposed Booth fixed-point 2-D DWT model
│   ├── dwt2_cdf97_ref.m                  # Floating-point CDF 9/7 reference model
│   ├── idwt2_cdf97_ref.m                 # Inverse reconstruction model
│   ├── compare_and_evaluate.m            # Single-image MSE/PSNR (>40 dB) evaluator
│   ├── evaluate_multiple_images.m        # Multi-image automated benchmark suite
│   ├── run_all_matlab.m                  # Master batch runner
│   └── images/                           # Diverse benchmark test images
│
├── test_data/                            # Hardware Simulation Vectors & Benchmark Data
│   ├── image_input_512x512.hex           # Test stimulus vectors
│   ├── expected_LL1.hex & expected_LL3.hex# Golden reference output vectors
│   └── images/                           # Test images (Barbara, Cameraman, Lena, etc.)
│
├── vivado_project/                       # Vivado Project Files
│   ├── DWT_2D_VLSI_Project.xpr           # Vivado project file
│   ├── dwt_constraints.xdc               # Timing constraints (100 MHz, WNS = +3.368 ns)
│   └── tb_dwt_2d_3level_behav.wcfg       # Simulation waveform configuration
│
├── python/                               # Functional Python Models
│   ├── gold_cdf97_model.py               # Golden reference model (imported by app.py)
│   ├── generate_test_vectors.py          # Generates .hex vectors for RTL simulation
│   ├── compare_models.py                 # Algorithmic validation model
│   ├── create_benchmark_dataset.py       # Benchmark dataset generator
│   └── plot_benchmark_gallery.py         # Visual gallery plotter
│
├── app.py                                # Streamlit interactive web demo application
├── test_rtl_behavioral.py                # Standalone 7-stage Python RTL behavioral tester
├── requirements.txt                      # Python dependencies list
├── run_demo.bat & run_demo.sh            # 1-Click web demo launchers
├── run_tests.bat                         # 1-Click test suite launcher
├── open_vivado.bat                       # 1-Click Vivado project launcher
├── create_vivado_project.tcl             # Recreate Vivado project from scratch
├── sim/run_rtl_sim.bat                   # 1-click batch simulation script
├── syn/run_synth_vivado.tcl              # 1-click Vivado synthesis TCL script
│
├── MATLAB_Code_Line_by_Line_Explanation.pdf  # Comprehensive line-by-line MATLAB PDF (8 pages)
├── RTL_and_TB_Code_Line_by_Line_Explanation.pdf# Comprehensive line-by-line RTL/TB PDF (12 pages)
├── Final_Year_Project_Report_Batch19.docx# Master 20.8-page project report document
├── Batch-19_Updated.pptx                 # Project presentation deck
├── README.md                             # Comprehensive project documentation
└── .gitignore                            # Clean Git ignore rules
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
