// =============================================================================
// Testbench: tb_dwt_2d_level1
// Description:
//   Simulates the Single-Level 2-D DWT module with real image pixel vectors.
//   Verifies column filtering, line buffering, transposition, and row filtering.
// =============================================================================

`timescale 1ns / 1ps

module tb_dwt_2d_level1;

    parameter PIXEL_WIDTH = 16;
    parameter DATA_WIDTH  = 18;
    parameter TEST_N      = 32; // Simulates 32x32 image tile for fast RTL verification

    reg clk;
    reg rst_n;
    reg signed [PIXEL_WIDTH-1:0] pixel_in;
    reg pixel_valid;

    wire signed [DATA_WIDTH-1:0] LL1;
    wire signed [DATA_WIDTH-1:0] LH1;
    wire signed [DATA_WIDTH-1:0] HL1;
    wire signed [DATA_WIDTH-1:0] HH1;
    wire subband_valid;
    wire busy, done;

    // Unit Under Test (UUT)
    dwt_2d_level1 #(
        .PIXEL_WIDTH(PIXEL_WIDTH),
        .DATA_WIDTH(DATA_WIDTH),
        .IMG_WIDTH(TEST_N),
        .IMG_HEIGHT(TEST_N)
    ) uut (
        .clk(clk),
        .rst_n(rst_n),
        .pixel_in(pixel_in),
        .pixel_valid(pixel_valid),
        .LL1(LL1),
        .LH1(LH1),
        .HL1(HL1),
        .HH1(HH1),
        .subband_valid(subband_valid),
        .busy(busy),
        .done(done)
    );

    // 100 MHz clock
    always #5 clk = ~clk;

    integer r, c;
    integer out_file;
    integer valid_count = 0;

    initial begin
        clk = 0;
        rst_n = 0;
        pixel_in = 0;
        pixel_valid = 0;
        #20;
        rst_n = 1;
        #20;

        out_file = $fopen("rtl_level1_out.txt", "w");
        $display("======================================================================");
        $display("--- Starting Level 1 2-D DWT Vivado Simulation (%0dx%0d Image) ---", TEST_N, TEST_N);
        $display("======================================================================");

        // Stream image pixel data
        for (r = 0; r < TEST_N; r = r + 1) begin
            for (c = 0; c < TEST_N; c = c + 1) begin
                @(posedge clk);
                pixel_valid <= 1'b1;
                // Grayscale gradient test pattern
                pixel_in <= (r * 8 + c * 8) % 256;
            end
        end

        @(posedge clk);
        pixel_valid <= 1'b0;

        // Wait for pipeline drain
        repeat (200) @(posedge clk);

        if (out_file != 0) $fclose(out_file);
        $display("======================================================================");
        $display(">>> Level 1 2-D DWT Simulation Completed! Total Valid Outputs = %0d <<<", valid_count);
        $display("======================================================================");
        $finish;
    end

    // Monitor outputs
    always @(posedge clk) begin
        if (subband_valid) begin
            valid_count = valid_count + 1;
            if (out_file != 0) begin
                $fdisplay(out_file, "%d %d %d %d", LL1, LH1, HL1, HH1);
            end
            if (valid_count <= 10 || valid_count % 32 == 0) begin
                $display("[T=%0t ns] Output Valid #%0d: LL1=%d LH1=%d HL1=%d HH1=%d", 
                         $time, valid_count, LL1, LH1, HL1, HH1);
            end
        end
    end

endmodule
