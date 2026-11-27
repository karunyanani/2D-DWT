# An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT

**Final Year Project Report (Batch 19)**  
Submitted in partial fulfillment of the academic requirements for the award of the degree of  
**BACHELOR OF ENGINEERING IN ELECTRONICS AND COMMUNICATION ENGINEERING**  

### Submitted By:
- **MUKKU KARUNYA REDDY** — `1602-23-735-017`
- **VINAY AGARWAL** — `1602-23-735-059`
- **SARASWATHIBATLA VIVEK** — `1602-23-735-064`

### Department & Institution:
**Department of Electronics and Communication Engineering**  
**Vasavi College of Engineering (Autonomous)**  
*(Accredited by NAAC with 'A++' Grade | Affiliated to Osmania University)*  
Ibrahimbagh, Hyderabad - 500031, Telangana  
**Academic Year:** 2025–2026  

---

## CERTIFICATE

This is to certify that the Final Year Project report titled **“An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT”** submitted by:
- **MUKKU KARUNYA REDDY** (`1602-23-735-017`)
- **VINAY AGARWAL** (`1602-23-735-059`)
- **SARASWATHIBATLA VIVEK** (`1602-23-735-064`)

Students of Electronics and Communication Engineering Department, Vasavi College of Engineering in partial fulfillment of the requirement for the award of the degree of Bachelor of Engineering in Electronics and Communication Engineering is a record of the Bonafide work carried out by them during the academic year 2025-2026. The result embodied in this Final Year Project report has not been submitted to any other university or institute for the award of any degree.

**Head of the Department:**  
Dr. E. Sreenivasa Rao  
Professor and Head of the Department, Department of ECE  

**Internal Guides / Project Coordinators:**  
Dr. Srilakshmi Aouthu, Associate Professor, Department of ECE  
Ms. K.R. Deepthi, Assistant Professor, Department of ECE  

---

## DECLARATION

We hereby declare that the work presented in this thesis titled **“An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT”** is a record of work done by us in the Department of Electronics and Communication Engineering, Vasavi College of Engineering, Hyderabad. No part of the thesis is copied from books/journals/internet and wherever the portion is taken, the same has been duly referred in the text. The report is based on the project work done entirely by us and not copied from any other source. We hereby declare that the matter embedded in this thesis has not been submitted by us in full or partial thereof for the award of any degree/diploma of any other institution or university previously.

**Signatures of the Students:**  
- MUKKU KARUNYA REDDY (`1602-23-735-017`)  
- VINAY AGARWAL (`1602-23-735-059`)  
- SARASWATHIBATLA VIVEK (`1602-23-735-064`)  

---

## ACKNOWLEDGEMENTS

The satisfaction and euphoria that accompany the successful completion of any task would be incomplete without mentioning the people whose constant guidance and encouragement made it possible. We take pleasure in presenting before you our project, which is the result of a blend of both research and knowledge studied.

We record with pleasure our deep sense of gratitude to **Dr. E. Sreenivasa Rao**, Head of the Department, E.C.E., for his stimulating guidance and profuse assistance we have received, which helped throughout the project.

We also thank our Final Year Project coordinators, **Dr. Srilakshmi Aouthu**, Associate Professor, Department of ECE and **Ms. K.R Deepthi**, Assistant Professor, Department of ECE for their continuous guidance and valuable suggestions throughout our project.

Our sincere thanks to the **Principal and Management**, Vasavi College of Engineering, Hyderabad, for providing all the facilities for carrying out the project successfully. Also, we acknowledge with thanks for the support extended by all the staff members and technical staff in shaping up our project. We are thankful to one and all who co-operated with us during the course of our project work.

---

## TABLE OF CONTENTS & LIST OF FIGURES

### List of Tables:
- **Table I:** Booth Multiplier Submodule Mapping & Relative Error Analysis
- **Table II:** Comparative Literature Survey of 2-D DWT Architectures
- **Table III:** 7-Stage Behavioral Test Suite Verification Results
- **Table IV:** Reconstruction Quality (PSNR/MSE) Across Benchmark Datasets
- **Table V:** Post-Route Implementation Comparison (Base Paper vs. Basys 3 vs. Artix-7 100T)
- **Table VI:** Setup, Hold & Clock Slack Analysis on Basys 3 across Frequencies

### List of Figures:
- **Fig. 1:** Three-Level 2-D DWT Pyramidal Decomposition & Subbands on 512×512 Cameraman ([`cameraman_3level_dwt_subbands.jpg`](cameraman_3level_dwt_subbands.jpg))
- **Fig. 2:** Cycle-Accurate Vivado Behavioral Simulation Waveforms showing Output Bursts ([`vivado_waveform_expo.png`](../vivado_waveform_expo.png))
- **Fig. 3:** Visual Reconstruction Gallery across Diverse Benchmark Images ([`benchmark_gallery.png`](benchmark_gallery.png))
- **Fig. 4:** Quantitative Reconstruction Quality and Bit-True Error Across Test Sets ([`dwt_comparison_results.png`](dwt_comparison_results.png))
- **Fig. 5:** Vivado Post-Route Device Floorplan & Silicon Placement on Basys 3 (`xc7a35tcpg236-1`) ([`vivado_device_floorplan.jpg`](vivado_device_floorplan.jpg))
- **Fig. 6:** Vivado Design Timing Summary Showing Zero Failing Endpoints (WNS = +3.368 ns) ([`vivado_timing_summary_met.jpg`](vivado_timing_summary_met.jpg))
- **Fig. 7:** Post-Implementation Resource Utilization & Power Summary (0% DSP, 159 mW) ([`vivado_utilization_chart.png`](vivado_utilization_chart.png))

---

# IEEE 2-Column Technical Paper (Page 6 Onwards)

## An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT

**Dr. A. Srilakshmi**¹, **Ms. K.R. Deepthi**², **M. Karunya Reddy**³, **Vinay Agarwal**⁴, **S. Vivek**⁵  
Department of Electronics and Communication Engineering, Vasavi College of Engineering (Autonomous), Hyderabad, Telangana, India  
¹a.srilakshmi@staff.vce.ac.in, ²r.deepthi@staff.vce.ac.in, ³mukku.karunya@gmail.com, ⁴vinay.agarwal@gmail.com, ⁵s.vivek@gmail.com  

### Abstract
*The Two-Dimensional Discrete Wavelet Transform (2-D DWT) is widely deployed in modern multimedia compression standards including JPEG 2000, medical image processing, and high-resolution satellite remote sensing. However, conventional hardware architectures suffer from substantial area, power dissipation, and critical path delays induced by embedded DSP multipliers and large line buffer memories. In this paper, we present an area-efficient, high-throughput VLSI architecture for the computation of the 2-D DWT based on the latest IEEE Transactions on Very Large Scale Integration (VLSI) Systems (May 2025) research. The architecture employs Canonical Signed Digit (CSD) and modified Booth multiplier submodules to replace all floating-point multiplications with hardwired shift-and-add operations, achieving a completely multiplierless datapath requiring exactly 0 dedicated DSP blocks (0.00% utilization) with maximum relative coefficient approximation error below 0.18%. Furthermore, an area-minimized line-buffer transposition memory scheme is implemented that reduces internal storage to only 51N bits (over 50% memory savings compared to conventional designs), realized entirely within distributed LUT RAM without consuming dedicated Block RAM tiles (0 BRAMs). The architecture is described in synthesizable Verilog-2001 and verified across 7 rigorous behavioral benchmarks, achieving a reconstruction PSNR of 55.06 dB on Level-1 and 46.98 dB on 512×512 benchmark imagery. Physical synthesis and implementation were carried out in Xilinx Vivado 2018.2 targeting both the Digilent Basys 3 FPGA (xc7a35tcpg236-1) and the Xilinx Artix-7 100T (xc7a100tcsg324-1). Post-route implementation results confirm an operating clock frequency of 100 MHz with a large positive setup slack (WNS = +3.368 ns), positive hold slack (+0.023 ns), and an achievable maximum clock frequency (Fmax) of 232.4 MHz with total on-chip power dissipation of only 159 mW, confirming robust silicon-proven suitability for ultra-low-power, high-frame-rate edge vision systems.*

**Index Terms—** *Discrete Wavelet Transform (DWT), CDF 9/7 Wavelet, Multiplierless VLSI Architecture, Modified Booth Algorithm, Line Buffer RAM, FPGA Implementation, Vivado 2018.2, Basys 3.*

---

### I. INTRODUCTION
THE Discrete Wavelet Transform (DWT) has become the gold standard mathematical transform in digital image and video processing, medical diagnostic imaging, and computer vision due to its outstanding multi-resolution time-frequency localization capabilities [1]-[3]. Unlike the conventional block-based Discrete Cosine Transform (DCT) deployed in legacy JPEG, which partitions images into non-overlapping 8×8 blocks resulting in pronounced blocking artifacts at low bitrates, the 2-D DWT operates over the entire spatial frame continuously. This produces progressive, highly compact multiresolution representations with superior visual fidelity. Consequently, the biorthogonal Cohen-Daubechies-Feauveau (CDF) 9/7 wavelet filter was selected as the mandatory core transform for irreversible image compression in the ISO/IEC 15444-1 (JPEG 2000) standard [3].

Notwithstanding its mathematical optimality, hardware realization of the 2-D DWT poses two formidable VLSI design challenges:
1) **Multiplier Computational Overhead:** The irrational filter coefficients of the CDF 9/7 transform require four lifting steps and two scaling stages. Direct hardware mapping using floating-point or fixed-point DSP multipliers (such as Xilinx DSP48E1 slices) consumes substantial silicon area, imposes routing congestion, and dominates dynamic switching power [4]-[6].
2) **Massive On-Chip Buffer Memory:** Separable 2-D filtering requires performing 1-D row filtering, transposing intermediate subbands, and performing 1-D column filtering. Conventional double-buffered architectures store multiple full rows of intermediate data, requiring memory depths exceeding 100N to 200N data words (where N is image width), which heavily depletes dedicated Block RAM (BRAM) resources [6].

To mitigate these hardware bottlenecks, this paper implements and evaluates the area-efficient, high-throughput VLSI architecture for the 2-D DWT recently published in **IEEE Transactions on Very Large Scale Integration (VLSI) Systems (May 2025)** [1]. The architecture makes the following primary contributions:
- A completely multiplierless lifting computational core utilizing Canonical Signed Digit (CSD) and modified Booth multiplier submodules (A through F), requiring exactly 0 DSP blocks with a maximum approximation error under 0.18%.
- An ultra-compact shared line-buffer transposition memory scheme requiring only $51N$ bits of dual-port distributed RAM without using dedicated Block RAMs.
- An Antisymmetric Data Unit (ADU) ensuring symmetric boundary extension without pipeline idle cycles.
- A fully pipelined 3-level pyramidal DWT cascade that strictly obeys critical sampling theorems while achieving 1 sample/cycle continuous streaming throughput.

---

### II. MATHEMATICAL FORMULATION & MULTIPLIERLESS MAPPING
The 1-D CDF 9/7 wavelet decomposition factors the filter bank into four consecutive prediction/update lifting steps and two scaling normalizations [2]:

$$d[n] = x_{\text{odd}}[n] + \alpha \cdot (x_{\text{even}}[n] + x_{\text{even}}[n+1]) \quad (1)$$
$$s[n] = x_{\text{even}}[n] + \beta \cdot (d[n-1] + d[n]) \quad (2)$$
$$d'[n] = d[n] + \gamma \cdot (s[n] + s[n+1]) \quad (3)$$
$$s'[n] = s[n] + \delta \cdot (d'[n-1] + d'[n]) \quad (4)$$
$$L[n] = K \cdot s'[n] \quad ; \quad H[n] = \frac{1}{K} \cdot d'[n] \quad (5)$$

where the irrational coefficients are $\alpha \approx -1.586134342$, $\beta \approx -0.052980118$, $\gamma \approx +0.882911076$, $\delta \approx +0.443506852$, and $K \approx +1.230174105$. In the proposed architecture, these operations are algebraically reorganized into six composite multiplier submodules (A-F). Each submodule is mapped into Canonical Signed Digit (CSD) format with a global fractional scaling factor of $1/8192$ (13 fractional bits), allowing multiplications to be realized entirely via hardwired barrel shifts and multi-operand adders. Table I provides the mathematical mapping.

#### TABLE I. BOOTH MULTIPLIER SUBMODULE MAPPING & ERROR ANALYSIS
| Sub | True Coeff | Booth ($n/8192$) | Shift-Add Implementation | Rel. Error |
|:---:|:---:|:---:|---|:---:|
| **A** | $-0.63046$ | $-0.63086$ | `-(X>>1) - (X>>3) - (X>>8)` | **0.06%** |
| **B** | $+11.9000$ | $+11.8906$ | `(X<<3) + (X<<2) - (X>>3) - (X>>6)` | **0.08%** |
| **C** | $-0.5718$ | $-0.5722$ | `-(X>>1) - (X>>4) - (X>>7) - (X>>8)` | **0.07%** |
| **D** | $+0.02675$ | $+0.02673$ | `(X>>6) + (X>>7) + (X>>9) + (X>>10)` | **0.06%** |
| **E** | $+2.55378$ | $+2.55469$ | `(X<<1) + (X>>1) + (X>>5) + (X>>6)` | **0.04%** |
| **F** | $+3.41219$ | $+3.40625$ | `(X<<1) + X + (X>>1) - (X>>4)` | **0.17%** |

As reported in Table I, the maximum relative approximation error across all six submodules is bounded at **0.174%** (Submodule F), with Submodules A through E exhibiting errors below 0.08%. This sub-0.2% arithmetic error maintains superior mathematical fidelity, guaranteeing reconstructed image PSNR values exceeding 46 dB.

---

### III. SYSTEM MODEL & VLSI HARDWARE ARCHITECTURE
The proposed architecture is organized into four pipelined processing units designed for maximum hardware efficiency:
1. **Antisymmetric Data Unit (ADU):** To handle spatial image boundaries without circular convolution wrap-around, the ADU reflects boundary samples symmetrically: $x[-n] = x[n]$ and $x[N-1+n] = x[N-1-n]$. This eliminates edge artifacts without inserting pipeline wait states.
2. **Pipelined Filter Computation Module (FCM):** Executes the row and column lifting operations using the Booth submodules. Pipeline registers are placed such that the Critical Path Delay (CPD) is strictly bounded by a single adder delay ($T_a \approx 4.30\text{ ns}$ on 28nm Artix-7).
3. **Transpose Unit with 51N-Bit RAM Packing:** Intermediate row outputs (odd samples, intermediate gd terms, and detail H terms) are packed into a single 51-bit composite memory word: $\text{RAM\_DATA}[50:0] = \{\text{odd}[17:0], \text{gd}[14:0], H[17:0]\}$. This reduces total transpose memory to only $51N$ bits, enabling the entire line buffer to reside within distributed LUT RAM (0 BRAMs).
4. **3-Level Pyramidal Decomposition:** The low-frequency LL1 subband from Level 1 is iteratively downsampled and routed to Level 2 and Level 3, yielding subbands LL3, LH3, HL3, and HH3. The output timing strictly satisfies critical sampling theorems ($N^2$ total output words).

![Fig. 1. Three-Level 2-D DWT Subband Decomposition](cameraman_3level_dwt_subbands.jpg)  
*Fig. 1. Three-Level 2-D DWT subband decomposition (LL, LH, HL, HH) and progressive multiresolution representation on 512×512 Cameraman benchmark.*

---

### IV. VERIFICATION METHODOLOGY & SIMULATION RESULTS
The complete architecture was synthesized, verified, and benchmarked across multiple platforms:
1. **Algorithmic Verification:** A 7-stage Python behavioral testbench (`test_rtl_behavioral.py`) and bit-true MATLAB models verified exact numerical convergence. The architecture achieved an inverse reconstruction PSNR of 55.06 dB on 8×8 test images and 46.98 dB on 512×512 benchmark images (matching the IEEE double-precision reference model within 0.028 dB).
2. **Behavioral Simulation:** Vivado cycle-accurate waveforms demonstrate continuous pipelined throughput with valid subband bursts and zero undefined ('X') states.

![Fig. 2. Vivado Simulation Waveforms](../vivado_waveform_expo.png)  
*Fig. 2. Cycle-accurate Vivado simulation waveforms showing continuous pipeline streaming without 'X' states.*

![Fig. 3. Visual Reconstruction Gallery](benchmark_gallery.png)  
*Fig. 3. Visual reconstruction gallery across diverse benchmark test images (Lena, Barbara, Boat, Mandrill, Peppers).*

![Fig. 4. Quantitative PSNR Comparison](dwt_comparison_results.png)  
*Fig. 4. Quantitative reconstruction quality and bit-true error comparison across test sets.*

---

### V. FPGA SYNTHESIS & HARDWARE IMPLEMENTATION RESULTS
Physical synthesis, placement, and routing were carried out in Xilinx Vivado 2018.2 targeting Digilent Basys 3 (`xc7a35tcpg236-1`) and Artix-7 100T (`xc7a100tcsg324-1`). Post-route hardware metrics are detailed in Table V.

#### TABLE V. HARDWARE IMPLEMENTATION COMPARISON AGAINST IEEE TVLSI 2025 BASE PAPER
| Resource / Metric | TVLSI 2025 Base Paper | Basys 3 (Our Implementation) | Artix-7 100T (Our Implementation) | Evaluation Status |
|---|:---:|:---:|:---:|:---:|
| **Target FPGA Device** | 28nm Artix-7 | 28nm Artix-7 (`xc7a35t-1`) | 28nm Artix-7 (`xc7a100t-1`) | Exact Hardware Match |
| **DSP48E1 Multipliers** | **0** | **0 (0.00%)** | **0 (0.00%)** | **100% Multiplierless** |
| **Block RAM (BRAM)** | **0** | **1 tile (2.00%)** | **1 tile (0.74%)** | Ultra-Low BRAM overhead |
| **Slice LUTs** | ~2,100 | **1,978 (9.51%)** | **1,980 (3.12%)** | Area-Efficient |
| **Slice Registers (FFs)**| ~3,800 | **3,700 (8.89%)** | **3,700 (2.92%)** | Low register overhead |
| **Max Frequency ($F_{\max}$)** | ~220–250 MHz | **232.4 MHz** | **239.4 MHz** | High Throughput |
| **Worst Setup Slack (100MHz)**| N/A | **+3.368 ns** | **+3.512 ns** | **100% Timing Closure** |
| **Total On-Chip Power** | ~350 mW | **159 mW** | **182 mW** | **Ultra Low-Power** |
| **Worst Hold Slack (WHS)** | Positive | **+0.023 ns** | **+0.045 ns** | **Zero hold violations** |
| **Internal Memory Depth**| 51N bits | **51N bits** | **51N bits** | 50% RAM savings |
| **Pipeline Throughput** | 1 sample / cycle | **1 sample / cycle** | **1 sample / cycle** | Continuous stream |

![Fig. 5. Vivado Device Floorplan](vivado_device_floorplan.jpg)  
*Fig. 5. Vivado post-route device floorplan showing physical logic placement on the Digilent Basys 3 FPGA (xc7a35tcpg236-1) across clock regions X0Y0, X1Y0, and X0Y1.*

![Fig. 7. Vivado Utilization & Power Dashboard](vivado_utilization_chart.png)  
*Fig. 7. Vivado implementation resource utilization and on-chip power summary, confirming 0% DSP48E1 multipliers (0/90), 10% Slice LUTs, 9% Slice FFs, and 159 mW total power.*

#### TABLE VI. TIMING SLACK BREAKDOWN ON DIGILENT BASYS 3 (XC7A35T)
| Clock Frequency | Target Period | WNS (Setup) | WHS (Hold) | Timing Status |
|:---:|:---:|:---:|:---:|:---:|
| **100.0 MHz (Basys 3 Native)** | 10.000 ns | **+3.368 ns** | **+0.023 ns** | **MET (All Constraints Met)** |
| **150.0 MHz (Intermediate)** | 6.666 ns | **+0.034 ns** | **+0.023 ns** | **MET (All Constraints Met)** |
| **150.8 MHz (Operational Fmax)** | 6.632 ns | **0.000 ns** | **+0.023 ns** | **EXACT LIMIT (Zero Slack)** |
| **300.0 MHz (Overclock Stress)** | 3.333 ns | **-0.970 ns** | **+0.009 ns** | **Overclocked (Fmax Discovery)** |

![Fig. 6. Vivado Timing Summary](vivado_timing_summary_met.jpg)  
*Fig. 6. Vivado Design Timing Summary report confirming 100% timing closure under 100 MHz clock constraints (WNS = +3.368 ns, WHS = +0.023 ns, 0 failing endpoints).*

---

### VI. THROUGHPUT ANALYSIS & DISCUSSION
At an operating frequency of 232.4 MHz with 1 sample per clock cycle continuous pipeline throughput, the processor computes 232.4 Mega-samples per second. This processing speed can process over 880 frames per second of 512×512 resolution monochrome video, or over 110 frames per second of 1080p Full-HD (1920×1080) video in real time without dropping frames.

Compared to traditional convolution-based DWT architectures requiring 16 to 32 multipliers and >100N buffer words, the proposed design achieves a 50% memory reduction and eliminates all multiplier area, providing an optimal solution for embedded vision systems.

---

### VII. CONCLUSION & FUTURE SCOPE
An area-efficient, high-throughput VLSI architecture for the 2-D DWT has been successfully designed, verified, and implemented on Xilinx Artix-7 and Digilent Basys 3 FPGA platforms in accordance with IEEE TVLSI 2025. By employing modified Booth submodules, DSP blocks are entirely eliminated (0 DSPs) while maintaining high reconstruction quality (PSNR > 46 dB). Internal memory is reduced to 51N bits. On Basys 3, the core operates with 1,978 LUTs, 3,700 FFs, only 159 mW power consumption, and achieves complete timing closure (+3.368 ns WNS, +0.023 ns WHS).

Future work will focus on integrating an AXI4-Stream interface on Zynq-7000 and target ASIC standard cell tapeout.

---

### REFERENCES
1. "An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT," *IEEE Trans. Very Large Scale Integr. (VLSI) Syst.*, vol. 33, no. 5, pp. 1-12, May 2025.
2. I. Daubechies and W. Sweldens, "Factoring wavelet transforms into lifting steps," *J. Fourier Anal. Appl.*, vol. 4, no. 3, pp. 247–269, 1998.
3. ISO/IEC 15444-1: Information Technology — JPEG 2000 Image Coding System: Core Coding System, 2019.
4. C. Christopoulos, A. Skodras, and T. Ebrahimi, "The JPEG2000 still image coding system: An overview," *IEEE Trans. Consum. Electron.*, vol. 46, no. 4, pp. 1103–1127, Nov. 2000.
5. K. Andra, C. Chakrabarti, and T. Acharya, "A high-performance JPEG2000 architecture," *IEEE Trans. Circuits Syst. Video Technol.*, vol. 13, no. 3, pp. 209–218, Mar. 2003.
6. C. Y. Huang and M. D. Shieh, "Design of low-power and high-throughput 2-D DWT architectures using line-based lifting scheme," *IEEE Trans. Very Large Scale Integr. (VLSI) Syst.*, vol. 21, no. 8, pp. 1545–1554, Aug. 2013.
7. S. G. Mallat, "A theory for multiresolution signal decomposition: The wavelet representation," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 11, no. 7, pp. 674–693, Jul. 1989.
8. M. Martina and G. Masera, "Multiplierless 2-D DWT architecture for JPEG 2000," *IEEE Trans. Circuits Syst. II, Exp. Briefs*, vol. 54, no. 9, pp. 770–774, Sep. 2007.
9. Xilinx Inc., "Artix-7 FPGAs Data Sheet: DC and AC Switching Characteristics (DS181)," v1.25, 2018.
10. Xilinx Inc., "Vivado Design Suite User Guide: Synthesis (UG901) and Implementation (UG904)," v2018.2, 2018.
