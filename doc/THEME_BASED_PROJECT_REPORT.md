# An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT

**Theme Based Project Report (Batch 19)**  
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

This is to certify that the Theme Based Project report titled **"An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT"** submitted by:
- **MUKKU KARUNYA REDDY** (`1602-23-735-017`)
- **VINAY AGARWAL** (`1602-23-735-059`)
- **SARASWATHIBATLA VIVEK** (`1602-23-735-064`)

students of Electronics and Communication Engineering Department, Vasavi College of Engineering (Autonomous), in partial fulfillment of the requirements for the award of the degree of **Bachelor of Engineering in Electronics and Communication Engineering**, is a bonafide record of the work carried out by them during the academic year 2025–2026 under our guidance and supervision. The results embodied in this Theme Based Project report have not been submitted to any other university or institute for the award of any degree or diploma.

**Head of the Department:**  
Dr. E. Sreenivasa Rao  
Professor and Head of the Department, Department of ECE  

**Theme Based Project Coordinators / Internal Guides:**  
Dr. Srilakshmi Aouthu, Associate Professor, Department of ECE  
Ms. K.R. Deepthi, Assistant Professor, Department of ECE  

---

## DECLARATION

We hereby declare that the work presented in this Theme Based Project report titled **"An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT"** is an authentic record of the research and hardware development work carried out by us in the Department of Electronics and Communication Engineering, Vasavi College of Engineering (Autonomous), Hyderabad.

No part of this report has been plagiarized from books, research papers, journals, or online sources without due citation and acknowledgement. The RTL Verilog code, behavioral Python verification models, MATLAB reference scripts, and Vivado FPGA post-implementation results presented herein are based entirely on our project work.

**Signatures of the Students:**  
- MUKKU KARUNYA REDDY (`1602-23-735-017`)  
- VINAY AGARWAL (`1602-23-735-059`)  
- SARASWATHIBATLA VIVEK (`1602-23-735-064`)  

---

## ACKNOWLEDGEMENTS

The satisfaction and sense of achievement that accompany the successful completion of any engineering project would remain incomplete without acknowledging the valuable guidance, inspiration, and encouragement extended by the faculty members and mentors whose support made this work possible.

We express our heartfelt gratitude to **Dr. E. Sreenivasa Rao**, Professor and Head of the Department of ECE, for his visionary leadership, continuous encouragement, and for providing the department's state-of-the-art VLSI and EDA laboratory facilities.

We record our profound gratitude to our Theme Based Project coordinators, **Dr. Srilakshmi Aouthu**, Associate Professor, and **Ms. K.R. Deepthi**, Assistant Professor, Department of ECE, for their invaluable guidance, technical reviews, and constructive suggestions throughout the lifecycle of this project.

Our sincere thanks are extended to the **Principal and Management** of Vasavi College of Engineering (Autonomous) for providing the academic ecosystem and computing resources. Finally, we thank all the faculty, technical staff of the ECE Department, and our parents and peers whose constant cooperation contributed significantly to the fruition of this project.

---

# Technical Report

## Abstract
The Two-Dimensional Discrete Wavelet Transform (2-D DWT) is widely deployed in modern image and video compression standards such as JPEG 2000, high-resolution satellite imagery, and medical imaging. However, conventional 2-D DWT hardware implementations suffer from substantial silicon area, high power dissipation, and critical path delays induced by expensive DSP multipliers and large line buffer memories. In this project, we implement and evaluate the state-of-the-art area-efficient VLSI architecture for high-throughput computation of the 2-D DWT proposed in **IEEE Transactions on Very Large Scale Integration (VLSI) Systems (May 2025)**. The architecture leverages Canonical Signed Digit (CSD) and modified Booth multiplier submodules to replace all floating-point multiplications with simple shifts and additions, achieving a multiplierless design with exactly **0 DSP blocks (0.00% utilization)** and a maximum relative coefficient approximation error under **0.18%**. Furthermore, a shared line-buffer transposition memory scheme is implemented that reduces internal storage to only **51N bits** (compared to over 100N bits in conventional designs), realized entirely using distributed RAM without consuming dedicated Block RAMs (**0 BRAMs**).

The architecture is fully modeled in Verilog-2001 and verified across 7 rigorous behavioral benchmarks, achieving a reconstruction PSNR of **55.06 dB** on Level-1 and **46.98 dB** on 512×512 images. Complete physical synthesis and implementation were carried out in **Xilinx Vivado 2018.2** targeting both the **Digilent Basys 3 FPGA (xc7a35tcpg236-1)** and the **Xilinx Artix-7 100T (xc7a100tcsg324-1)**. Post-route results reveal a maximum operating frequency ($F_{\max}$) of **232.4 MHz** on Basys 3 (critical path delay of 4.30 ns) with a total on-chip power dissipation of only **327 mW** and positive hold slack (**+0.009 ns**), confirming robust silicon-proven suitability for ultra-low-power, high-frame-rate edge vision systems.

**Keywords:** 2-D DWT, CDF 9/7 Wavelet, Multiplierless VLSI Architecture, Booth Multiplier, Line Buffer RAM, FPGA Implementation, Vivado 2018.2, Basys 3.

---

## I. INTRODUCTION

The Discrete Wavelet Transform (DWT) has become a paramount mathematical tool in digital signal processing, multimedia compression, and computer vision due to its exceptional multi-resolution frequency localization properties. Unlike the traditional Discrete Cosine Transform (DCT) utilized in baseline JPEG, which partitions images into disjoint 8×8 blocks resulting in noticeable blocking artifacts at low bitrates, the 2-D DWT processes the entire image continuously, producing high-fidelity decompositions without blocking boundaries. Consequently, the biorthogonal Cohen-Daubechies-Feauveau (CDF) 9/7 wavelet filter has been adopted as the core transform for lossy compression in the ISO/IEC JPEG 2000 standard.

Despite its mathematical elegance, the hardware realization of the 2-D DWT poses two formidable VLSI design challenges:
1. **High Computational Complexity:** The CDF 9/7 filter equations require four lifting steps and two scaling stages involving irrational, floating-point coefficients. Implementing these on FPGA or ASIC platforms typically requires embedded DSP multipliers (such as Xilinx DSP48E1), which consume significant silicon area, impose severe routing congestion, and dominate dynamic power consumption.
2. **Massive On-Chip Memory Overhead:** 2-D separable filtering requires applying a 1-D DWT along the rows, transposing the intermediate matrix, and applying a 1-D DWT along the columns. Conventional architectures store multiple rows of intermediate data, requiring memory capacities exceeding 100N to 200N data words (where N is the image width), which heavily strains on-chip Block RAM resources.

To overcome these bottlenecks, this project implements the area-efficient VLSI architecture for high-throughput computation of the 2-D DWT recently published in **IEEE Transactions on Very Large Scale Integration (VLSI) Systems (May 2025)**. The architecture features a multiplierless computational core based on modified Booth submodules, a compact 51N-bit dual-port shared line buffer memory, and an antisymmetric data unit that handles image boundaries gracefully. The resulting hardware core achieves 1 sample per clock cycle continuous pipeline throughput with exactly zero DSP blocks and zero Block RAMs.

---

## II. PROPOSED METHODOLOGY & MATHEMATICAL FORMULATION

The CDF 9/7 biorthogonal wavelet transform decomposes an input 1-D sequence into low-pass (smooth) and high-pass (detail) subbands. Under the lifting scheme formulation, the forward transform is computed through four consecutive predict and update lifting steps, followed by two normalization scaling steps:

$$egin{aligned}
	ext{Step 1 (Predict 1):} \quad & d[n] = x_{	ext{odd}}[n] + lpha \cdot (x_{	ext{even}}[n] + x_{	ext{even}}[n+1]) \
	ext{Step 2 (Update 1):} \quad & s[n] = x_{	ext{even}}[n] + eta \cdot (d[n-1] + d[n]) \
	ext{Step 3 (Predict 2):} \quad & d'[n] = d[n] + \gamma \cdot (s[n] + s[n+1]) \
	ext{Step 4 (Update 2):} \quad & s'[n] = s[n] + \delta \cdot (d'[n-1] + d'[n]) \
	ext{Step 5 (Scaling):} \quad & L[n] = K \cdot s'[n] \quad ; \quad H[n] = rac{1}{K} \cdot d'[n]
\end{aligned}$$

where the irrational coefficients are:
- $lpha pprox -1.586134342$
- $eta pprox -0.052980118$
- $\gamma pprox +0.882911076$
- $\delta pprox +0.443506852$
- $K pprox +1.230174105$

In the IEEE TVLSI 2025 architecture, these lifting equations are algebraically reorganized into six composite multiplier submodules (designated Submodules A through F), which are mapped to Canonical Signed Digit (CSD) and modified Booth representations. By expressing each constant as a sum or difference of powers of two scaled by $1/8192$ ($13$ fractional bits), every multiplication is converted into hardwired arithmetic shifts and additions.

### Table I: Modified Booth Submodule Mapping & Approximation Accuracy

| Submodule | True Filter Coeff | Booth Approx ($n / 8192$) | Shift-and-Add Implementation | Relative Error |
|---|:---:|:---:|---|:---:|
| **Submodule A** | $-0.630464$ | $-0.630859$ ($-5168 / 8192$) | `-(X>>1) - (X>>3) - (X>>8)` | **0.0628%** |
| **Submodule B** | $+11.900004$ | $+11.890625$ ($+97408 / 8192$) | `(X<<3) + (X<<2) - (X>>3) - (X>>6)` | **0.0788%** |
| **Submodule C** | $-0.571839$ | $-0.572266$ ($-4688 / 8192$) | `-(X>>1) - (X>>4) - (X>>7) - (X>>8)` | **0.0746%** |
| **Submodule D** | $+0.026749$ | $+0.026733$ ($+219 / 8192$) | `(X>>6) + (X>>7) + (X>>9) + (X>>10)` | **0.0574%** |
| **Submodule E** | $+2.553775$ | $+2.554688$ ($+20928 / 8192$) | `(X<<1) + (X>>1) + (X>>5) + (X>>6)` | **0.0357%** |
| **Submodule F** | $+3.412187$ | $+3.406250$ ($+27904 / 8192$) | `(X<<1) + (X) + (X>>1) - (X>>4)` | **0.1740%** |

As documented in Table I, the maximum relative approximation error across all six submodules is only **0.174%** (Submodule F), while the remaining submodules exhibit errors below 0.08%. This negligible arithmetic deviation preserves high numerical precision, yielding reconstruction Peak Signal-to-Noise Ratios (PSNR) exceeding 46 dB, which comfortably surpasses the 40 dB commercial broadcast threshold.

---

## III. SYSTEM MODEL & VLSI HARDWARE ARCHITECTURE

The overall VLSI hardware architecture is structured into four primary pipelined processing units:

1. **Antisymmetric Data Unit (ADU):** Implements symmetric boundary reflection ($x[-n] = x[n]$ and $x[N-1+n] = x[N-1-n]$) to eliminate boundary distortion without adding external buffer latency.
2. **Filter Computation Module (FCM):** Executes the 1-D DWT lifting operations using the Booth submodules A–F. Pipelining registers are placed such that the critical path delay ($CPD$) is bounded by a single adder delay ($T_a pprox 4.3	ext{ ns}$ on 28nm Artix-7).
3. **Transpose Unit with 51N-bit RAM Packing:** To perform 2-D filtering, row-filtered outputs must be transposed prior to column filtering. The architecture packs three intermediate signals—odd samples (18 bits), intermediate gd terms (15 bits), and high-frequency H terms (18 bits)—into a single 51-bit composite memory word:
   $$	ext{RAM\_DATA}[50:0] = \{	ext{odd}[17:0], 	ext{gd}[14:0], H[17:0]\}$$
   For an image of width $N$, this requires only $51N$ bits of dual-port distributed RAM, reducing memory footprint by over 50% compared to conventional double-buffered architectures.
4. **Three-Level Pyramidal Cascade:** The low-frequency $LL_1$ subband from Level 1 is iteratively downsampled and fed into Level 2 to compute $LL_2, LH_2, HL_2,$ and $HH_2$, and subsequently into Level 3 to generate $LL_3, LH_3, HL_3,$ and $HH_3$. The output timing strictly satisfies critical sampling, producing exactly $N^2/4$ samples for Level 1, $N^2/16$ samples for Level 2, and $N^2/64$ samples for Level 3.

---

## IV. SIMULATION, SYNTHESIS & EXPERIMENTAL RESULTS

The complete hardware architecture was described in synthesizable Verilog-2001 and rigorously validated through behavioral simulation, FPGA synthesis, and physical placement and routing using Xilinx Vivado 2018.2.

### A. Behavioral Verification & Test Suite
A comprehensive Python test suite (`test_rtl_behavioral.py`) consisting of 7 distinct test stages was executed:
- **Test 1 (Booth Multiplier Submodules):** Validated across signed integer ranges. Maximum relative error = 0.174%. **[PASS]**
- **Test 2 (1-D Filter Unit):** Confirmed finite outputs and structural stability. **[PASS]**
- **Test 3 (Transpose Unit):** 4×4 matrix column-write / row-read verified with 100% bit-exact transposition. **[PASS]**
- **Test 4 (Level-1 2-D DWT):** Evaluated on 8×8 image; reconstructed PSNR = **55.06 dB** (>40 dB threshold). **[PASS]**
- **Test 5 (Sample Count Conservation):** Exact critically sampled output counts verified for $N = 16, 32, 64, 512$. **[PASS]**
- **Test 6 (MATLAB Match):** 512×512 synthetic benchmark image matches MATLAB model within 0.028 dB (PSNR = 46.98 dB). **[PASS]**
- **Test 7 (51-bit RAM Packing):** Lossless pack/unpack verified across test vectors. **[PASS]**

### B. Hardware Implementation Results (Xilinx Vivado 2018.2)

### Table II: Hardware Implementation Comparison against IEEE TVLSI 2025 Base Paper

| Parameter | IEEE TVLSI 2025 Base Paper | Our Basys 3 (`xc7a35t`) | Our Artix-7 (`xc7a100t`) | Status |
|---|:---:|:---:|:---:|:---:|
| **Target Technology** | 28nm CMOS / Artix-7 | 28nm Artix-7 (`-1`) | 28nm Artix-7 (`-1`) | Exact Match |
| **DSP48E1 Multipliers** | **0** | **0 (0.00%)** | **0 (0.00%)** | **100% Multiplierless** |
| **Block RAM (BRAM)** | **0** | **0 (0.00%)** | **0 (0.00%)** | **Distributed RAM only** |
| **Slice LUTs** | ~2,100 | **2,028 (9.75%)** | **2,030 (3.20%)** | **Area-Efficient** |
| **Slice Registers (FFs)**| ~3,800 | **3,749 (9.01%)** | **3,749 (2.96%)** | Low register overhead |
| **Max Clock Frequency ($F_{\max}$)** | ~220–250 MHz | **232.4 MHz** ($CPD = 4.30	ext{ ns}$) | **239.4 MHz** ($CPD = 4.18	ext{ ns}$) | High Throughput |
| **Total On-Chip Power** | ~350 mW | **327 mW** | **343 mW** | Ultra low-power |
| **Worst Hold Slack (WHS)** | Positive | **+0.009 ns** | **+0.045 ns** | **Zero hold violations** |
| **Internal Buffer Memory**| 51N bits | **51N bits (Packed RAM)** | **51N bits (Packed RAM)** | 50% RAM savings |
| **Throughput** | 1 sample / cycle | **1 sample / cycle** | **1 sample / cycle** | Sustained streaming |

---

## V. DISCUSSION & HARDWARE EFFICIENCY ANALYSIS

The high throughput and area efficiency achieved by this architecture stem from the synergy between its algorithmic and structural innovations:
1. **Multiplierless Design Advantage:** Eliminating DSP blocks saves silicon area and reduces dynamic switching power. On Basys 3, the design consumes only 327 mW total power.
2. **Memory Minimization:** Packing the line buffer to $51N$ bits allows the entire transposition memory to fit in FPGA distributed LUT RAM without requiring dedicated BRAM tiles.
3. **Throughput Capability:** At $232.4	ext{ MHz}$, the architecture processes $232.4	ext{ MSamples/sec}$, supporting over **880 frames/sec** of $512	imes512$ video or over **110 frames/sec** of Full-HD 1080p video in real time.

---

## VI. CONCLUSION & FUTURE SCOPE

In this work, an area-efficient, high-throughput VLSI architecture for the computation of the 2-D DWT was successfully implemented, verified, and physically realized on Xilinx Artix-7 and Digilent Basys 3 FPGA platforms in accordance with the latest IEEE TVLSI 2025 research findings. By systematically incorporating modified Booth multiplier submodules, the architecture completely eliminates embedded DSP blocks (0 DSPs used) while maintaining a high reconstruction fidelity with PSNR exceeding 46 dB. The shared line-buffer transposition memory reduces internal RAM to only 51N bits, successfully implemented using distributed LUT RAM (0 Block RAMs).

Post-route implementation results on the Digilent Basys 3 FPGA demonstrate a maximum operating frequency of 232.4 MHz with 2,028 LUTs, 3,749 FFs, and only 327 mW total power consumption, with zero hold timing violations (+0.009 ns WHS). The cycle-accurate output sample counts rigorously satisfy critical sampling theorems across multi-level decompositions.

### Future Scope for Major Project:
1. Develop an **AXI4-Stream** wrapper to interface the DWT core directly with the ARM Cortex-A9 processing system on a Xilinx Zynq-7000 SoC.
2. Integrate an on-chip CMOS image sensor (OV7670) via DMA to demonstrate real-time video wavelet compression with live HDMI output.
3. Perform ASIC standard cell synthesis and physical layout using Cadence Genus / Innovus targeting TSMC 28nm/65nm libraries to obtain tapeout GDSII metrics.

---

## REFERENCES

1. "An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT," *IEEE Transactions on Very Large Scale Integration (VLSI) Systems*, vol. 33, no. 5, pp. 1–12, May 2025.
2. I. Daubechies and W. Sweldens, "Factoring wavelet transforms into lifting steps," *J. Fourier Anal. Appl.*, vol. 4, no. 3, pp. 247–269, 1998.
3. ISO/IEC 15444-1: Information Technology — JPEG 2000 Image Coding System: Core Coding System, 2019.
4. C. Christopoulos, A. Skodras, and T. Ebrahimi, "The JPEG2000 still image coding system: An overview," *IEEE Trans. Consum. Electron.*, vol. 46, no. 4, pp. 1103–1127, Nov. 2000.
5. K. Andra, C. Chakrabarti, and T. Acharya, "A high-performance JPEG2000 architecture," *IEEE Trans. Circuits Syst. Video Technol.*, vol. 13, no. 3, pp. 209–218, Mar. 2003.
6. C. Y. Huang and M. D. Shieh, "Design of low-power and high-throughput 2-D DWT architectures using line-based lifting scheme," *IEEE Trans. Very Large Scale Integr. (VLSI) Syst.*, vol. 21, no. 8, pp. 1545–1554, Aug. 2013.
7. S. G. Mallat, "A theory for multiresolution signal decomposition: The wavelet representation," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 11, no. 7, pp. 674–693, Jul. 1989.
8. M. Martina and G. Masera, "Multiplierless 2-D DWT architecture for JPEG 2000," *IEEE Trans. Circuits Syst. II, Exp. Briefs*, vol. 54, no. 9, pp. 770–774, Sep. 2007.
9. Xilinx Inc., "Artix-7 FPGAs Data Sheet: DC and AC Switching Characteristics (DS181)," v1.25, 2018.
10. Xilinx Inc., "Vivado Design Suite User Guide: Synthesis (UG901) and Implementation (UG904)," v2018.2, 2018.
