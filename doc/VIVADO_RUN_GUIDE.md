# Vivado Execution Guide: 2-D DWT VLSI Architecture

**B.E. Final Year Project | Vasavi College of Engineering**  
**Tool Version:** Xilinx Vivado (2018.2 or newer)  
**Target Board/Part:** Xilinx Artix-7 `xc7a100tcsg324-1` (Nexys 4 DDR / Basys 3) or Zynq-7000 `xc7z020clg484-1` (ZedBoard)

---

## Method 1: Automatic 1-Click Setup (Recommended)

### Step 1: Open Vivado
* Launch **Vivado 2018.2** from your Windows Start Menu or Desktop.

### Step 2: Run the Project Creation Script
* In Vivado's bottom window, locate the **Tcl Console** tab.
* Type or paste the following command and hit **Enter**:
  ```tcl
  cd {C:/Users/KARUNYA/OneDrive/Desktop/final year prj}
  source create_vivado_project.tcl
  ```
* **What this does automatically:**
  1. Creates a structured project named `DWT_2D_VLSI_Project`.
  2. Adds all synthesizable Verilog files from `rtl/`.
  3. Adds all simulation testbenches from `tb/`.
  4. Automatically configures the top module (`dwt_2d_level1` or `dwt_2d_top_3level`).
  5. Creates a 300 MHz timing clock constraint (`3.33 ns`).

---

## Method 2: Manual GUI Step-by-Step Setup

If you prefer setting up through the Vivado graphical interface:

1. **Create New Project:**
   * Open Vivado $\rightarrow$ Click **Create Project** $\rightarrow$ Click **Next**.
   * Project Name: `DWT_2D_VLSI_Project`
   * Project Location: `C:/Users/KARUNYA/OneDrive/Desktop/final year prj/vivado_project`
   * Check **Do not specify sources at this time** $\rightarrow$ Click **Next**.

2. **Select Target FPGA Part:**
   * Category: **General Purpose**
   * Family: **Artix-7**
   * Package: **csg324**
   * Speed: **-1**
   * Select Part: **`xc7a100tcsg324-1`** $\rightarrow$ Click **Next** $\rightarrow$ **Finish**.

3. **Add Design Sources:**
   * In the **Flow Navigator** on the left, click **Add Sources**.
   * Select **Add or create design sources** $\rightarrow$ Click **Next**.
   * Click **Add Directories** $\rightarrow$ Navigate to `final year prj/rtl` $\rightarrow$ Click **OK**.
   * Ensure *Scan and add subdirectories* is checked $\rightarrow$ Click **Finish**.

4. **Add Simulation Testbenches:**
   * In **Flow Navigator**, click **Add Sources** again.
   * Select **Add or create simulation sources** $\rightarrow$ Click **Next**.
   * Click **Add Directories** $\rightarrow$ Select `final year prj/tb` $\rightarrow$ Click **Finish**.

---

## Running Behavioral Simulation

1. **Set Simulation Top Module:**
   * In the **Sources** pane $\rightarrow$ expand **Simulation Sources** $\rightarrow$ `sim_1`.
   * Right-click on **`tb_dwt_2d_level1`** (or `tb_booth_submodules`) $\rightarrow$ Click **Set as Top**.

2. **Launch Simulator:**
   * In the **Flow Navigator** (left pane), under **Simulation**, click **Run Simulation** $\rightarrow$ **Run Behavioral Simulation**.
   * The Vivado Simulator (XSIM) waveform window will open.

3. **Waveform Analysis:**
   * Click the **Run All** button (or press `F3`) or type `run 100us` in the Tcl Console.
   * Key signals to observe:
     * `clk`: 100 MHz clock toggling.
     * `pixel_in`: Incoming 16-bit pixel stream.
     * `pixel_valid`: Handshake input.
     * `LL1`, `LH1`, `HL1`, `HH1`: The 4 computed subbands.
     * `subband_valid`: Asserts high when filtered subband coefficients are produced.

---

## Running Synthesis & Inspecting Hardware Utilization

1. **Set Synthesis Top Module:**
   * In the **Sources** pane $\rightarrow$ expand **Design Sources**.
   * Right-click on **`dwt_2d_level1`** (for single-level) or **`dwt_2d_top_3level`** (for 3-level) $\rightarrow$ Select **Set as Top**.

2. **Run Synthesis:**
   * In **Flow Navigator**, under **Synthesis**, click **Run Synthesis**.
   * Select number of CPU jobs (e.g., 4 or 8) $\rightarrow$ Click **OK**.
   * Wait 1–2 minutes for synthesis to finish.

3. **Key Viva & Seminar Results to Inspect:**
   * Once synthesis completes, click **Open Synthesized Design** $\rightarrow$ Click **Report Utilization**.
   * **Verification Points to Show Your External Examiner:**
     1. **DSPs = 0:** Confirms the architecture is **100% multiplierless** (Booth-encoded adder trees).
     2. **LUT & FF Consumption:** Look at the Look-Up Tables and Flip-Flops utilized.
     3. **Block RAM (BRAM):** Confirms `line_buffer_ram` utilizes FPGA Block RAM for the 51-bit line buffer.
     4. **Timing Summary:** Under *Synthesis*, click **Report Timing Summary** $\rightarrow$ verify positive slack for 300 MHz ($F_{max} > 300\text{ MHz}$).

---

## Switching Between Single-Level and Three-Level DWT

* **To test Single-Level 2-D DWT:**
  * Design Top: `dwt_2d_level1`
  * Simulation Top: `tb_dwt_2d_level1`
* **To test Multi-Level (3-Level) 2-D DWT:**
  * Design Top: `dwt_2d_top_3level`
  * Simulation Top: `tb_dwt_2d_3level`

