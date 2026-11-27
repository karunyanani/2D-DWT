# Project Seminar Presentation Deck Outline

**Department of Electronics and Communication Engineering**  
**Vasavi College of Engineering (Autonomous), Hyderabad**  
**B.E. VII Sem - Project Seminar (2026-27) | Batch - 19**

---

### Slide 1: Title Slide
* **Title:** Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D Discrete Wavelet Transform (DWT)
* **Students:**
  1. Mukku Karunya Reddy (1602-23-735-017)
  2. Vinay Kumar Agrawal (1602-23-735-059)
  3. Saraswatibhatla Vivek (1602-23-735-064)
* **Supervisor:** Dr. Vibha D. Kulkarni (Assistant Professor, Dept. of ECE)
* **Base Paper:** IEEE Transactions on Very Large Scale Integration (VLSI) Systems, Vol. 33, No. 5, May 2025.

---

### Slide 2: Outline
1. Introduction & Motivation
2. Limitations of Existing DWT Architectures
3. Key Contributions of Proposed VLSI Architecture
4. Modified Flipping Formulation & Memory Optimization
5. Multiplierless Booth-Approximated 2-Stage Adder Trees
6. Pipelined Architecture & Critical Path Delay ($T_{CPD} \approx T_a$)
7. Multilevel Folded Datapath (Near-100% Hardware Utilization)
8. RTL Hardware Implementation Hierarchy
9. Simulation, Verification & Image Quality Benchmarking
10. Hardware Resource Comparison (FPGA/ASIC)
11. Conclusion & Future Scope

---

### Slide 3: Introduction & Motivation
* **Role of 2-D DWT:** Core compression engine in image/video standards (JPEG2000, medical imaging, aerospace camera systems).
* **CDF 9/7 Wavelet:** The gold standard biorthogonal filter for lossy compression, offering high energy compaction and artifact-free reconstruction.
* **Hardware Challenge:** Real-time processing of high-resolution images ($512 \times 512$ up to $1920 \times 1080$) at high frame rates requires excessive memory and multiplier resources on FPGAs/ASICs.

---

### Slide 4: Problem Statement & Existing Limitations
* **Multiplier Overhead:** A 16-bit multiplier consumes $> 10\times$ more silicon area/transistors than an adder of identical width. Traditional architectures employ 12 to 105 multipliers.
* **Large Intermediate RAM Bit-Width:** The conventional flipping scheme requires $62N$ bits of line buffer RAM storage.
* **Critical Path Bottlenecks:** Previous architectures suffer from delays of $T_m + 2T_a$ or long multiplier delays $T_m$, limiting the maximum clock frequency ($F_{max} < 240\text{ MHz}$).
* **Hardware Underutilization in Multilevel DWT:** Downsampling doubles the data arrival interval at higher decomposition levels, causing conventional architectures to drop to $\approx 50\%$ Hardware Utilization Efficiency (HUE).

---

### Slide 5: Key Architectural Innovations (Base Paper IEEE TVLSI 2025)
1. **Normalization Advancement for RAM Bit-Width Reduction:**
   * Modifies intermediate variable coefficients to cut storage to **$51N$ bits** (saving **17.74%** memory without changing RAM depth $N$).
2. **Multiplierless Design via Booth-Approximated Adder Trees:**
   * Eliminates multipliers completely ($N_{MUL} = 0$). All 6 forward multiplications are split into 2-stage adder trees.
3. **Pipelined Datapath with $T_{CPD} \approx T_a$:**
   * Critical path bounded by a single adder delay $T_a$, enabling $F_{max} > 320\text{ MHz}$ and throughput of $2S/T_a$.
4. **Folded Architecture for Multilevel 2-D DWT:**
   * Combines fully expanded (Level 1), intra-submodule folded (Level 2), and inter-submodule folded (Level 3) datapaths to maintain **$\approx 100\%$ HUE**.

---

### Slide 6: Modified Lifting Equations (Eq 2a – 2h)
$$\frac{1}{\alpha} y(2n+1) = \frac{1}{\alpha} x(2n+1) + x(2n) + x(2n+2) \quad (2a)$$
$$\frac{1}{\alpha\beta} y(2n) = \frac{1}{\alpha\beta} x(2n) + \frac{1}{\alpha} y(2n-1) + \frac{1}{\alpha} y(2n+1) \quad (2b)$$
$$\frac{\gamma\delta}{K} y(2n) = \frac{1}{\alpha\beta} y(2n) \times \frac{\alpha\beta\gamma\delta}{K} \quad (2c)$$
$$\frac{\delta}{K} y(2n-1) = \frac{1}{\alpha} y(2n-1) \times \frac{\alpha\delta}{K} \quad (2d)$$
$$\frac{1}{K} y(2n-2) = \frac{\gamma\delta}{K} y(2n-2) \times \frac{1}{\gamma\delta} \quad (2e)$$
$$\frac{\delta}{K} H(2n-1) = \frac{\gamma\delta}{K} y(2n-2) + \frac{\gamma\delta}{K} y(2n) + \frac{\delta}{K} y(2n-1) \quad (2f)$$
$$\frac{1}{K} L(2n-2) = \frac{\delta}{K} H(2n-3) + \frac{\delta}{K} H(2n-1) + \frac{1}{K} y(2n-2) \quad (2g)$$
$$K H(2n-1) = \frac{\delta}{K} H(2n-1) \times \frac{K^2}{\delta} \quad (2h)$$
* Total arithmetic operations: Exactly 8 additions and 6 multiplications (no increase in operation count).

---

### Slide 7: RAM Bit-Width Optimization (Table I)
* Intermediate column variables stored across line buffers for $N$-length input:
  * **RAM 1:** $y(2n-1)/\alpha \rightarrow 18\text{ bits}$
  * **RAM 2:** $\gamma\delta y(2n-2)/K \rightarrow 15\text{ bits}$
  * **RAM 3:** $\delta H(2n-3)/K \rightarrow 18\text{ bits}$
* **Total Storage:** **$51N$ bits**
  * Compared to Traditional Lifting ($55N$ bits): **7.27% savings**
  * Compared to Conventional Flipping ($62N$ bits): **17.74% savings**

---

### Slide 8: Multiplierless Booth Submodules (Table III)
Each multiplication operation uses a 2-stage adder structure with 13-bit fractional scaling ($2^{-13} = 1/8192$):

| Submodule | Target Multiplier | Approx Value | 3-Adder Decomposed Expression |
| :---: | :---: | :---: | :---: |
| **A** | $1/\alpha$ | -5168 | $-(2^2 + 1)2^{10} - 2^5 - 2^4$ |
| **B** | $1/\alpha\beta$ | +97408 | $(2^1 + 1)2^{15} - 2^{10} + 2^7$ |
| **C** | $\alpha\delta/K$ | -4688 | $-(2^3 + 1)2^9 - (2^2 + 1)2^4$ |
| **D** | $\alpha\beta\gamma\delta/K$ | +219 | $2^8 - 2^5 - (2^2 + 1)$ |
| **E** | $1/\gamma\delta$ | +20928 | $(2^2 + 1)2^{12} + 2^9 - 2^6$ |
| **F** | $K^2/\delta$ | +27904 | $2^{15} - 2^{12} - 2^9 - 2^8$ |

---

### Slide 9: Pipelined Datapath & ADU Unit (Fig. 8 & 9)
* **ADU (Arithmetic Data Unit):** Combines an adder with a pipeline DFF register.
* Restricts critical path delay to $T_a$, removing long multiplier logic paths.
* Clock frequency surpasses existing architectures by at least **18.06%**.

---

### Slide 10: Multilevel Folded Architecture (Near-100% HUE)
* **Level 1 (512×512):** 26 fully expanded ADUs process data every clock cycle ($1T_{clk}$) $\rightarrow HUE = 100\%$.
* **Level 2 (256×256):** Data arrives every $2T_{clk}$. Employs intra-submodule folding (paired adders reused) and inter-channel multiplexing $\rightarrow HUE \approx 100\%$.
* **Level 3 (128×128):** Data arrives every $4T_{clk}$. Reuses front and rear submodules with 4-to-1 multiplexed ADUs $\rightarrow HUE \approx 100\%$.

---

### Slide 11: RTL Hardware Implementation Hierarchy
```
dwt_2d_top_3level.v (Top-Level Chip)
├── dwt_2d_level1.v (Level 1: 512x512)
│   ├── line_buffer_ram.v (51-bit synchronous BRAM)
│   ├── filter_computation_module.v (Column Filter)
│   │   ├── booth_submodule_a to f (2-stage adder trees)
│   │   └── adu.v (Adder + DFF)
│   ├── transpose_module.v (Dual-bank ping-pong memory)
│   ├── filter_computation_module.v (Row Filter for L)
│   └── filter_computation_module.v (Row Filter for H)
├── RAM-0 (Inter-level buffer, depth 512)
├── dwt_2d_level1.v (Level 2: 256x256, folded)
├── RAM-4 (Inter-level buffer, depth 256)
└── dwt_2d_level1.v (Level 3: 128x128, folded)
```

---

### Slide 12: Image Quality Evaluation (PSNR & MSE)
Reconstruction results across 5 standard $512 \times 512$ benchmark images:

| Image Name | Features / Scene | Level 1 PSNR | Level 2 PSNR | Level 3 PSNR | Quality Standard (> 40 dB) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Synthetic Lena** | Smooth portraits, highlights | **46.65 dB** | **41.10 dB** | 37.73 dB | **PASSED** |
| **Barbara Textures**| Directional frequency lines | **46.87 dB** | **41.37 dB** | 38.09 dB | **PASSED** |
| **Peppers Curved** | Curved shapes & gradients | **47.45 dB** | **41.91 dB** | 38.55 dB | **PASSED** |
| **Cameraman Edges** | Sharp contrast step boundaries | **48.55 dB** | **42.92 dB** | 39.59 dB | **PASSED** |
| **Aircraft Cargo Hold** | Aviation cargo hold scene | **47.58 dB** | **42.05 dB** | 38.70 dB | **PASSED** |

---

### Slide 13: Hardware Resource Benchmark Comparison
| Metric / Parameter | Traditional Lifting | Flipping Scheme | Proposed Architecture |
| :--- | :---: | :---: | :---: |
| **Multipliers ($N_{MUL}$)** | 12 – 105 | 6 – 72 | **0 (Multiplierless)** |
| **RAM Storage Bit-Width** | $55N$ bits | $62N$ bits | **$51N$ bits (-17.74%)** |
| **Critical Path Delay (CPD)** | $T_m + 2T_a$ | $T_m$ | **$T_a$ (Single Adder)** |
| **System Throughput** | $1/(T_m + 2T_a)$ | $1/T_m$ | **$2S / T_a$ (High Speed)** |
| **Hardware Utilization (HUE)** | ~50% | ~50% | **~100% (Folded)** |
| **Max Clock Frequency ($F_{max}$)** | ~180 MHz | ~240 MHz | **$> 320\text{ MHz}$** |
| **Reconstructed PSNR (Level 1)** | > 40 dB | > 40 dB | **47.07 dB** |

---

### Slide 14: Conclusion & Future Scope
* **Conclusion:**
  * Successfully designed, modeled, and verified an area-efficient, high-throughput 3-level 2-D DWT architecture based on IEEE TVLSI 2025.
  * Achieved 100% multiplierless computation via Booth encoding, saving $17.74\%$ line-buffer RAM bit-width and restricting the CPD to a single adder delay $T_a$.
  * Demonstrated superior image reconstruction quality ($> 46\text{ dB}$ Level-1 PSNR) across all test scenarios.
* **Future Scope:**
  * Integration with Embedded Block Coding with Optimal Truncation (EBCOT) for full JPEG2000 compression pipeline.
  * Extension to adaptive wavelet packet transforms for medical imaging applications.

