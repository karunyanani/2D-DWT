// =============================================================================
// Module: dwt_2d_level1   (FINAL CORRECTED v4)
// Description:
//   Single-Level 2-D CDF 9/7 DWT Engine.
//
// Architecture:
//   Column Filter  →  direct-feed  →  Row Filter
//
// Key corrections vs previous versions:
//   1. cf_x2n2 uses `pix_ext` (current pixel) NOT lb[sel][col] (stale non-blocking value)
//   2. cf_bfirst = first row-pair (in_row==2), cf_blast = last row-pair (in_row==N-1)
//      (NOT column-position based — the column filter's symmetric extension is VERTICAL)
//   3. Last-odd-row: cf_x2n1 = pix_ext (current row), cf_x2n2 = pix_ext (sym.ext)
//   4. No transpose module — column filter output is ALREADY in the correct row-major
//      order for the row filter.
//   5. Row filter: collects even/odd sample pairs from the col-filter output stream;
//      fires on every 2nd sample; produces (N/2)^2 valid output counts.
//
// Firing rule for column filter:
//   Row-pair n fires when in_row = 2n+2 (even, n=0..N/2-2)  AND
//   Row-pair N/2-1 fires when in_row = N-1 (odd, boundary ext for x(2n+2)).
//   Total: N × N/2 column-filter fires → N × N/2 cf_valid_out events.
//   Row filter fires on every 2nd event → (N/2)^2 output samples per subband.
// =============================================================================

`timescale 1ns / 1ps

module dwt_2d_level1 #(
    parameter PIXEL_WIDTH = 16,
    parameter DATA_WIDTH  = 18,
    parameter IMG_WIDTH   = 32,
    parameter IMG_HEIGHT  = 32
)(
    input  wire                           clk,
    input  wire                           rst_n,
    input  wire signed [PIXEL_WIDTH-1:0]  pixel_in,
    input  wire                           pixel_valid,

    output reg  signed [DATA_WIDTH-1:0]   LL1,
    output reg  signed [DATA_WIDTH-1:0]   LH1,
    output reg  signed [DATA_WIDTH-1:0]   HL1,
    output reg  signed [DATA_WIDTH-1:0]   HH1,
    output reg                            subband_valid,

    output reg                            busy,
    output reg                            done
);

    localparam COL_HALF = IMG_WIDTH  / 2;   // N/2
    localparam ROW_HALF = IMG_HEIGHT / 2;   // M/2

    // =========================================================================
    // Section 1 — Three rotating input line buffers
    // =========================================================================
    reg signed [DATA_WIDTH-1:0] lb0 [0:IMG_WIDTH-1];
    reg signed [DATA_WIDTH-1:0] lb1 [0:IMG_WIDTH-1];
    reg signed [DATA_WIDTH-1:0] lb2 [0:IMG_WIDTH-1];

    integer ii;
    initial begin
        for (ii = 0; ii < IMG_WIDTH; ii = ii + 1) begin
            lb0[ii] = 0; lb1[ii] = 0; lb2[ii] = 0;
        end
    end

    reg [9:0] in_col;    // 0..IMG_WIDTH-1
    reg [9:0] in_row;    // 0..IMG_HEIGHT-1
    reg [1:0] lb_sel;    // which buffer is being written NOW

    // Sign-extend pixel to DATA_WIDTH safely (avoid {0{...}} when PIXEL_WIDTH == DATA_WIDTH)
    wire signed [DATA_WIDTH-1:0] pix_ext = $signed(pixel_in);

    // Column filter driver signals
    reg                         cf_valid;
    reg signed [DATA_WIDTH-1:0] cf_x2n;    // x(2n)   = row in_row-2 (even)
    reg signed [DATA_WIDTH-1:0] cf_x2n1;   // x(2n+1) = row in_row-1 (odd)
    reg signed [DATA_WIDTH-1:0] cf_x2n2;   // x(2n+2) = row in_row   (even, current pixel)
    reg                         cf_bfirst;  // 1 when processing first row-pair (n=0)
    reg                         cf_blast;   // 1 when processing last  row-pair (n=N/2-1)

    // ── Line buffer write + column filter trigger ─────────────────────────────
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            in_col    <= 0; in_row  <= 0; lb_sel  <= 0;
            cf_valid  <= 0;
            cf_bfirst <= 0; cf_blast <= 0;
            cf_x2n    <= {DATA_WIDTH{1'b0}};
            cf_x2n1   <= {DATA_WIDTH{1'b0}};
            cf_x2n2   <= {DATA_WIDTH{1'b0}};
            busy      <= 0; done    <= 0;
        end else if (pixel_valid) begin
            busy <= 1; done <= 0;

            // --- Store current pixel into rotating line buffer ---
            // lb_sel tells us which buffer receives row in_row.
            case (lb_sel)
                2'd0: lb0[in_col] <= pix_ext;
                2'd1: lb1[in_col] <= pix_ext;
                default: lb2[in_col] <= pix_ext;
            endcase

            // --- Column filter firing condition ---
            // Row-pair n is computed when row 2n+2 arrives (even row ≥ 2).
            // Last row-pair (n=N/2-1) is computed when row N-1 arrives (odd if N even).
            //
            //   NORMAL CASE (in_row even, ≥ 2):
            //     x(2n)   = row in_row-2 → stored FULLY in lb[(lb_sel+1)%3]
            //     x(2n+1) = row in_row-1 → stored FULLY in lb[(lb_sel+2)%3]
            //     x(2n+2) = row in_row   = pix_ext  ← CURRENT PIXEL (not lb[lb_sel]!)
            //
            //   LAST-ROW CASE (in_row == IMG_HEIGHT-1, odd if N even):
            //     x(2n)   = row in_row-1 → stored FULLY in lb[(lb_sel+2)%3]
            //     x(2n+1) = row in_row   = pix_ext  ← CURRENT PIXEL
            //     x(2n+2) = pix_ext (symmetric ext: x(N) ≡ x(N-2) → use pix_ext for x(2n+1))
            //
            // BOUNDARY FLAGS for filter_computation_module (vertical direction):
            //   cf_bfirst = 1 for first row-pair  (in_row == 2)
            //   cf_blast  = 1 for last row-pair   (in_row == IMG_HEIGHT-1)

            if (in_row >= 2 && (in_row[0] == 1'b0)) begin
                // ── Normal even row ──────────────────────────────────────────
                cf_valid  <= 1;
                cf_bfirst <= (in_row == 2);
                cf_blast  <= 1'b0;   // last row-pair only triggers at in_row=N-1

                case (lb_sel)
                    2'd0: begin
                        cf_x2n  <= lb1[in_col];   // row in_row-2 (in lb1)
                        cf_x2n1 <= lb2[in_col];   // row in_row-1 (in lb2)
                        cf_x2n2 <= pix_ext;        // row in_row   (CURRENT, not lb0!)
                    end
                    2'd1: begin
                        cf_x2n  <= lb2[in_col];   // row in_row-2 (in lb2)
                        cf_x2n1 <= lb0[in_col];   // row in_row-1 (in lb0)
                        cf_x2n2 <= pix_ext;        // row in_row   (CURRENT, not lb1!)
                    end
                    default: begin
                        cf_x2n  <= lb0[in_col];   // row in_row-2 (in lb0)
                        cf_x2n1 <= lb1[in_col];   // row in_row-1 (in lb1)
                        cf_x2n2 <= pix_ext;        // row in_row   (CURRENT, not lb2!)
                    end
                endcase

            end else if (in_row == IMG_HEIGHT - 1) begin
                // ── Last row (odd for even N) — boundary extension ────────────
                // x(2n+2) = x(2n) (symmetric). We set cf_blast=1 so the filter uses
                // boundary_last=1 → x_sum = x_even_curr + x_even_curr (correct ext).
                cf_valid  <= 1;
                cf_bfirst <= 1'b0;
                cf_blast  <= 1'b1;

                case (lb_sel)
                    2'd0: begin
                        cf_x2n  <= lb2[in_col];   // row in_row-1 (even)
                        cf_x2n1 <= pix_ext;        // row in_row   (odd, CURRENT)
                        cf_x2n2 <= pix_ext;        // sym ext (ignored when blast=1)
                    end
                    2'd1: begin
                        cf_x2n  <= lb0[in_col];   // row in_row-1 (even)
                        cf_x2n1 <= pix_ext;        // row in_row   (odd, CURRENT)
                        cf_x2n2 <= pix_ext;        // sym ext
                    end
                    default: begin
                        cf_x2n  <= lb1[in_col];   // row in_row-1 (even)
                        cf_x2n1 <= pix_ext;        // row in_row   (odd, CURRENT)
                        cf_x2n2 <= pix_ext;        // sym ext
                    end
                endcase

            end else begin
                cf_valid  <= 0;
                cf_bfirst <= 0;
                cf_blast  <= 0;
            end

            // --- Advance pixel counters ---
            if (in_col == IMG_WIDTH - 1) begin
                in_col  <= 0;
                lb_sel  <= (lb_sel == 2) ? 0 : lb_sel + 1;
                if (in_row == IMG_HEIGHT - 1) begin
                    in_row <= 0; done <= 1; busy <= 0;
                end else begin
                    in_row <= in_row + 1;
                end
            end else begin
                in_col <= in_col + 1;
            end

        end else begin
            cf_valid  <= 0;
            cf_bfirst <= 0;
            cf_blast  <= 0;
        end
    end

    // =========================================================================
    // Section 2 — Column filter (51-bit RAM-based intermediate storage)
    // =========================================================================
    wire [50:0] cf_ram_rdata, cf_ram_wdata;
    wire        cf_ram_we;
    reg  [9:0]  cf_ram_addr;

    // RAM address tracks the column being processed (registered one cycle behind)
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) cf_ram_addr <= 0;
        else if (cf_valid) cf_ram_addr <= in_col;
    end

    line_buffer_ram #(
        .DATA_WIDTH(51), .DEPTH(IMG_WIDTH), .ADDR_WIDTH(10)
    ) u_cf_ram (
        .clk(clk), .rst_n(rst_n),
        .we(cf_ram_we),
        .waddr(cf_ram_addr), .din(cf_ram_wdata),
        .raddr(cf_ram_addr), .dout(cf_ram_rdata)
    );

    wire signed [DATA_WIDTH-1:0] cf_L_out, cf_H_out;
    wire                         cf_valid_out;

    filter_computation_module #(.DATA_WIDTH(DATA_WIDTH)) u_col_filter (
        .clk(clk), .rst_n(rst_n),
        .valid_in(cf_valid),
        .is_col_filter(1'b1),
        .boundary_first(cf_bfirst),
        .boundary_last(cf_blast),
        .x_even_curr(cf_x2n),
        .x_odd(cf_x2n1),
        .x_even_next(cf_x2n2),
        .ram_rdata(cf_ram_rdata),
        .ram_wdata(cf_ram_wdata),
        .ram_we(cf_ram_we),
        .L_out(cf_L_out),
        .H_out(cf_H_out),
        .valid_out(cf_valid_out)
    );

    // =========================================================================
    // Section 3 — Row filter driver
    //
    // The column filter outputs are ALREADY in the correct row-major order:
    //   Row-pair 0: col 0,1,...,IMG_WIDTH-1   (IMG_WIDTH consecutive samples)
    //   Row-pair 1: col 0,1,...,IMG_WIDTH-1
    //   ...
    //   Row-pair N/2-1: col 0,1,...,IMG_WIDTH-1
    //
    // The row filter takes IMG_WIDTH samples per row-pair and produces COL_HALF outputs.
    // Each pair (even, odd) of consecutive samples drives ONE row-filter computation.
    //
    // On EVEN beat (rf_phase=0): store x(2m) in hold registers.
    // On ODD  beat (rf_phase=1): fire row filter with:
    //   x_even_curr = hold (= x(2m))
    //   x_odd       = current cf_L/H_out (= x(2m+1))
    //   x_even_next = hold (symmetric extension: best approximation available)
    //   boundary_first = (rf_col == 0)   first column-pair of this row
    //   boundary_last  = (rf_col == COL_HALF-1)  last column-pair
    // =========================================================================
    reg signed [DATA_WIDTH-1:0] hold_L, hold_H;
    reg        rf_phase;      // 0=even beat, 1=odd beat
    reg [9:0]  rf_col;        // 0..COL_HALF-1 (column-pair index)
    reg        rf_valid;
    reg signed [DATA_WIDTH-1:0] rf_x2m_L,  rf_x2m1_L,  rf_x2m2_L;
    reg signed [DATA_WIDTH-1:0] rf_x2m_H,  rf_x2m1_H,  rf_x2m2_H;
    reg                        rf_bfirst, rf_blast;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            hold_L   <= 0; hold_H   <= 0;
            rf_phase <= 0; rf_col   <= 0;
            rf_valid <= 0;
            rf_x2m_L <= 0; rf_x2m1_L <= 0; rf_x2m2_L <= 0;
            rf_x2m_H <= 0; rf_x2m1_H <= 0; rf_x2m2_H <= 0;
            rf_bfirst <= 0; rf_blast  <= 0;
        end else begin
            rf_valid <= 0;   // default: no output this cycle

            if (cf_valid_out) begin
                if (rf_phase == 1'b0) begin
                    // Even beat — store x(2m) in hold registers, wait for x(2m+1)
                    hold_L   <= cf_L_out;
                    hold_H   <= cf_H_out;
                    rf_phase <= 1'b1;

                end else begin
                    // Odd beat — x(2m+1) arrived; fire row filter
                    rf_x2m_L  <= hold_L;         // x(2m)
                    rf_x2m1_L <= cf_L_out;        // x(2m+1)
                    rf_x2m2_L <= hold_L;          // x(2m+2) ≈ x(2m)  [sym. ext.]
                    rf_x2m_H  <= hold_H;
                    rf_x2m1_H <= cf_H_out;
                    rf_x2m2_H <= hold_H;

                    rf_bfirst <= (rf_col == 10'd0);
                    rf_blast  <= (rf_col == COL_HALF - 1);
                    rf_valid  <= 1'b1;

                    if (rf_col == COL_HALF - 1)
                        rf_col <= 10'd0;
                    else
                        rf_col <= rf_col + 1'b1;

                    rf_phase <= 1'b0;
                end
            end
        end
    end

    // =========================================================================
    // Section 4 — Row filter instances
    //   L-channel → LL (low-low) and LH (low-high)
    //   H-channel → HL (high-low) and HH (high-high)
    // =========================================================================
    wire signed [DATA_WIDTH-1:0] LL_raw, LH_raw;
    wire row_L_valid;

    filter_computation_module #(.DATA_WIDTH(DATA_WIDTH)) u_row_L (
        .clk(clk), .rst_n(rst_n),
        .valid_in(rf_valid),
        .is_col_filter(1'b0),
        .boundary_first(rf_bfirst),
        .boundary_last(rf_blast),
        .x_even_curr(rf_x2m_L),
        .x_odd(rf_x2m1_L),
        .x_even_next(rf_x2m2_L),
        .ram_rdata(51'd0), .ram_wdata(), .ram_we(),
        .L_out(LL_raw), .H_out(LH_raw), .valid_out(row_L_valid)
    );

    wire signed [DATA_WIDTH-1:0] HL_raw, HH_raw;
    wire row_H_valid;

    filter_computation_module #(.DATA_WIDTH(DATA_WIDTH)) u_row_H (
        .clk(clk), .rst_n(rst_n),
        .valid_in(rf_valid),
        .is_col_filter(1'b0),
        .boundary_first(rf_bfirst),
        .boundary_last(rf_blast),
        .x_even_curr(rf_x2m_H),
        .x_odd(rf_x2m1_H),
        .x_even_next(rf_x2m2_H),
        .ram_rdata(51'd0), .ram_wdata(), .ram_we(),
        .L_out(HL_raw), .H_out(HH_raw), .valid_out(row_H_valid)
    );

    // =========================================================================
    // Section 5 — Output registration
    // =========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            LL1           <= {DATA_WIDTH{1'b0}};
            LH1           <= {DATA_WIDTH{1'b0}};
            HL1           <= {DATA_WIDTH{1'b0}};
            HH1           <= {DATA_WIDTH{1'b0}};
            subband_valid <= 1'b0;
        end else begin
            subband_valid <= row_L_valid & row_H_valid;
            if (row_L_valid & row_H_valid) begin
                LL1 <= LL_raw;
                LH1 <= LH_raw;
                HL1 <= HL_raw;
                HH1 <= HH_raw;
            end
        end
    end

endmodule
