// =============================================================================
// Testbench: tb_booth_submodules
// Description:
//   Validates all 6 forward Booth submodules (A to F) against expected products.
// =============================================================================

`timescale 1ns / 1ps

module tb_booth_submodules;

    parameter IN_WIDTH  = 18;
    parameter OUT_WIDTH = 18;

    reg clk;
    reg rst_n;
    reg signed [IN_WIDTH-1:0] din;

    wire signed [OUT_WIDTH-1:0] dout_a;
    wire signed [OUT_WIDTH-1:0] dout_b;
    wire signed [OUT_WIDTH-1:0] dout_c;
    wire signed [OUT_WIDTH-1:0] dout_d;
    wire signed [OUT_WIDTH-1:0] dout_e;
    wire signed [OUT_WIDTH-1:0] dout_f;

    // Instantiate all 6 submodules
    booth_submodule_a #(.IN_WIDTH(IN_WIDTH), .OUT_WIDTH(OUT_WIDTH)) u_a (.clk(clk), .rst_n(rst_n), .din(din), .dout(dout_a));
    booth_submodule_b #(.IN_WIDTH(IN_WIDTH), .OUT_WIDTH(OUT_WIDTH)) u_b (.clk(clk), .rst_n(rst_n), .din(din), .dout(dout_b));
    booth_submodule_c #(.IN_WIDTH(IN_WIDTH), .OUT_WIDTH(OUT_WIDTH)) u_c (.clk(clk), .rst_n(rst_n), .din(din), .dout(dout_c));
    booth_submodule_d #(.IN_WIDTH(IN_WIDTH), .OUT_WIDTH(OUT_WIDTH)) u_d (.clk(clk), .rst_n(rst_n), .din(din), .dout(dout_d));
    booth_submodule_e #(.IN_WIDTH(IN_WIDTH), .OUT_WIDTH(OUT_WIDTH)) u_e (.clk(clk), .rst_n(rst_n), .din(din), .dout(dout_e));
    booth_submodule_f #(.IN_WIDTH(IN_WIDTH), .OUT_WIDTH(OUT_WIDTH)) u_f (.clk(clk), .rst_n(rst_n), .din(din), .dout(dout_f));

    // Clock generator: 100 MHz (10 ns period)
    always #5 clk = ~clk;

    integer errors = 0;
    reg signed [IN_WIDTH-1:0] test_val;

    task check_values;
        input signed [IN_WIDTH-1:0] in_v;
        reg signed [31:0] exp_a, exp_b, exp_c, exp_d, exp_e, exp_f;
        begin
            din = in_v;
            // 2 clock cycles latency
            @(posedge clk);
            @(posedge clk);
            #1;
            exp_a = (in_v * -5168) >>> 13;
            exp_b = (in_v * 97408) >>> 13;
            exp_c = (in_v * -4688) >>> 13;
            exp_d = (in_v * 219) >>> 13;
            exp_e = (in_v * 20928) >>> 13;
            exp_f = (in_v * 27904) >>> 13;

            if (dout_a !== exp_a[OUT_WIDTH-1:0]) begin
                $display("ERROR A: in=%d exp=%d got=%d", in_v, exp_a[OUT_WIDTH-1:0], dout_a);
                errors = errors + 1;
            end
            if (dout_b !== exp_b[OUT_WIDTH-1:0]) begin
                $display("ERROR B: in=%d exp=%d got=%d", in_v, exp_b[OUT_WIDTH-1:0], dout_b);
                errors = errors + 1;
            end
            if (dout_c !== exp_c[OUT_WIDTH-1:0]) begin
                $display("ERROR C: in=%d exp=%d got=%d", in_v, exp_c[OUT_WIDTH-1:0], dout_c);
                errors = errors + 1;
            end
            if (dout_d !== exp_d[OUT_WIDTH-1:0]) begin
                $display("ERROR D: in=%d exp=%d got=%d", in_v, exp_d[OUT_WIDTH-1:0], dout_d);
                errors = errors + 1;
            end
            if (dout_e !== exp_e[OUT_WIDTH-1:0]) begin
                $display("ERROR E: in=%d exp=%d got=%d", in_v, exp_e[OUT_WIDTH-1:0], dout_e);
                errors = errors + 1;
            end
            if (dout_f !== exp_f[OUT_WIDTH-1:0]) begin
                $display("ERROR F: in=%d exp=%d got=%d", in_v, exp_f[OUT_WIDTH-1:0], dout_f);
                errors = errors + 1;
            end
        end
    endtask

    initial begin
        clk = 0;
        rst_n = 0;
        din = 0;
        #20;
        rst_n = 1;
        #20;

        $display("--- Starting Booth Submodules Verification ---");
        check_values(18'sd100);
        check_values(18'sd500);
        check_values(18'sd1024);
        check_values(-18'sd250);
        check_values(18'sd0);
        check_values(18'sd2048);

        if (errors == 0) begin
            $display(">>> ALL BOOTH SUBMODULES PASSED 100%% SUCCESSFULLY! <<<");
        end else begin
            $display(">>> FAILED with %0d errors <<<", errors);
        end
        $finish;
    end

endmodule

