// =============================================================================
// Testbench: tb_dwt_2d_3level
// Description:
//   Top-level verification of the 3-Level 2-D DWT Architecture.
//   FIX v2:
//     - Counter variables declared without initial assignment in declaration
//       (use reset block instead to avoid Verilog-2001 simulator issues).
//     - Extended drain window to 3000 cycles to allow all 3 levels to flush.
//     - Added expected output counts for verification.
//     - Prints first 5 valid outputs for each level.
//     - Final count vs expected comparison displayed.
// =============================================================================

`timescale 1ns / 1ps

module tb_dwt_2d_3level;

    parameter PIXEL_WIDTH = 16;
    parameter DATA_WIDTH  = 18;
    parameter TEST_N      = 32;      // Simulate 32x32 image for fast run

    // Expected output counts for a TEST_N × TEST_N image:
    //   Level 1: (TEST_N/2) × (TEST_N/2) = (N/2)^2
    //   Level 2: (TEST_N/4) × (TEST_N/4)
    //   Level 3: (TEST_N/8) × (TEST_N/8)
    localparam EXPECTED_L1 = (TEST_N/2) * (TEST_N/2);   // 256 for 32x32
    localparam EXPECTED_L2 = (TEST_N/4) * (TEST_N/4);   //  64
    localparam EXPECTED_L3 = (TEST_N/8) * (TEST_N/8);   //  16

    reg clk;
    reg rst_n;
    reg signed [PIXEL_WIDTH-1:0] pixel_in;
    reg pixel_valid;

    wire signed [DATA_WIDTH-1:0] LH1, HL1, HH1;
    wire valid1;
    wire signed [DATA_WIDTH-1:0] LH2, HL2, HH2;
    wire valid2;
    wire signed [DATA_WIDTH-1:0] LL3, LH3, HL3, HH3;
    wire valid3;
    wire busy, done;

    // Instantiate DUT
    dwt_2d_top_3level #(
        .PIXEL_WIDTH(PIXEL_WIDTH),
        .DATA_WIDTH(DATA_WIDTH),
        .IMG_WIDTH(TEST_N),
        .IMG_HEIGHT(TEST_N)
    ) uut (
        .clk(clk),
        .rst_n(rst_n),
        .pixel_in(pixel_in),
        .pixel_valid(pixel_valid),
        .LH1(LH1), .HL1(HL1), .HH1(HH1), .valid_level1(valid1),
        .LH2(LH2), .HL2(HL2), .HH2(HH2), .valid_level2(valid2),
        .LL3(LL3), .LH3(LH3), .HL3(HL3), .HH3(HH3), .valid_level3(valid3),
        .busy(busy), .done(done)
    );

    // 10 ns clock period
    always #5 clk = ~clk;

    // Output counters — declared as integers (no inline initialisation)
    integer cnt1, cnt2, cnt3;
    integer r, c;

    initial begin
        // Initialise
        clk         = 1'b0;
        rst_n       = 1'b0;
        pixel_in    = {PIXEL_WIDTH{1'b0}};
        pixel_valid = 1'b0;
        cnt1        = 0;
        cnt2        = 0;
        cnt3        = 0;

        // Reset pulse
        repeat (5) @(posedge clk);
        rst_n = 1'b1;
        repeat (3) @(posedge clk);

        $display("=================================================================");
        $display("  3-Level 2-D DWT RTL Simulation  (%0dx%0d image)", TEST_N, TEST_N);
        $display("  Expected L1=%0d  L2=%0d  L3=%0d samples", EXPECTED_L1, EXPECTED_L2, EXPECTED_L3);
        $display("=================================================================");

        // Stream all pixels row by row
        for (r = 0; r < TEST_N; r = r + 1) begin
            for (c = 0; c < TEST_N; c = c + 1) begin
                @(posedge clk);
                pixel_valid <= 1'b1;
                // Test pattern: ramp with prime weights to exercise all coefficients
                pixel_in    <= (r * 7 + c * 5) % 256;
            end
        end

        // Deassert valid and drain the pipeline
        @(posedge clk);
        pixel_valid <= 1'b0;

        // Allow Level 1, 2, and 3 pipelines to fully drain
        // Each filter has 7 pipeline stages; 3 levels cascaded = ~21 pipeline stages
        // Add 500 cycles margin for all pipeline stages and inter-level delays
        repeat (500) @(posedge clk);

        // Final result report
        $display("=================================================================");
        $display("  RESULTS:");
        $display("  Level 1 valid outputs : %0d  (expected %0d)  %s",
                  cnt1, EXPECTED_L1, (cnt1 == EXPECTED_L1) ? "PASS" : "MISMATCH");
        $display("  Level 2 valid outputs : %0d  (expected %0d)  %s",
                  cnt2, EXPECTED_L2, (cnt2 == EXPECTED_L2) ? "PASS" : "MISMATCH");
        $display("  Level 3 valid outputs : %0d  (expected %0d)  %s",
                  cnt3, EXPECTED_L3, (cnt3 == EXPECTED_L3) ? "PASS" : "MISMATCH");
        $display("=================================================================");
        $finish;
    end

    // ── Level 1 monitor ──────────────────────────────────────────────────────
    always @(posedge clk) begin
        if (valid1) begin
            cnt1 = cnt1 + 1;
            if (cnt1 <= 5)
                $display("[%0t ns] L1 #%0d : LH1=%0d  HL1=%0d  HH1=%0d",
                          $time, cnt1, LH1, HL1, HH1);
        end
    end

    // ── Level 2 monitor ──────────────────────────────────────────────────────
    always @(posedge clk) begin
        if (valid2) begin
            cnt2 = cnt2 + 1;
            if (cnt2 <= 5)
                $display("[%0t ns] L2 #%0d : LH2=%0d  HL2=%0d  HH2=%0d",
                          $time, cnt2, LH2, HL2, HH2);
        end
    end

    // ── Level 3 monitor ──────────────────────────────────────────────────────
    always @(posedge clk) begin
        if (valid3) begin
            cnt3 = cnt3 + 1;
            $display("[%0t ns] L3 #%0d : LL3=%0d  LH3=%0d  HL3=%0d  HH3=%0d",
                      $time, cnt3, LL3, LH3, HL3, HH3);
        end
    end

endmodule
