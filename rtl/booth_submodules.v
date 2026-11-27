// =============================================================================
// Module: booth_submodules
// Description:
//   Multiplierless Booth-approximated computation submodules A to F.
//   Based on Table III and Fig. 4 of the paper:
//     "An Area-Efficient VLSI Architecture for High-Throughput Computation of the 2-D DWT"
//   Each multiplication is decomposed into 2 stages of addition (3 adders total).
//   Pipeline registers are inserted after each stage, ensuring CPD ~ Ta.
//   Scale: 13 fractional bits (right shift by 13).
// =============================================================================

`timescale 1ns / 1ps

// -----------------------------------------------------------------------------
// Submodule A: Multiplier 1/alpha ~ -5168 / 8192
// Expression: -(2^2 + 1)*2^10 - 2^5 - 2^4
// -----------------------------------------------------------------------------
module booth_submodule_a #(
    parameter IN_WIDTH  = 18,
    parameter OUT_WIDTH = 18
)(
    input  wire                          clk,
    input  wire                          rst_n,
    input  wire signed [IN_WIDTH-1:0]    din,
    output reg  signed [OUT_WIDTH-1:0]   dout
);
    localparam CALC_WIDTH = IN_WIDTH + 16;

    wire signed [CALC_WIDTH-1:0] in_ext = {{ (CALC_WIDTH - IN_WIDTH){din[IN_WIDTH-1]} }, din};

    // Stage 1 Adders
    reg signed [CALC_WIDTH-1:0] r1; // (in << 2) + in = 5*in
    reg signed [CALC_WIDTH-1:0] r2; // (in << 5) + (in << 4) = 48*in

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1 <= {CALC_WIDTH{1'b0}};
            r2 <= {CALC_WIDTH{1'b0}};
        end else begin
            r1 <= (in_ext <<< 2) + in_ext;
            r2 <= (in_ext <<< 5) + (in_ext <<< 4);
        end
    end

    // Stage 2 Adder: -(r1 << 10) - r2 = -5120*in - 48*in = -5168*in
    reg signed [CALC_WIDTH-1:0] prod;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            prod <= {CALC_WIDTH{1'b0}};
            dout <= {OUT_WIDTH{1'b0}};
        end else begin
            prod <= -(r1 <<< 10) - r2;
            dout <= prod[13 +: OUT_WIDTH]; // Right shift by 13
        end
    end
endmodule


// -----------------------------------------------------------------------------
// Submodule B: Multiplier 1/(alpha*beta) ~ 97408 / 8192
// Expression: (2^1 + 1)*2^15 - 2^10 + 2^7 = (3)*32768 - 896 = 97408
// -----------------------------------------------------------------------------
module booth_submodule_b #(
    parameter IN_WIDTH  = 18,
    parameter OUT_WIDTH = 18
)(
    input  wire                          clk,
    input  wire                          rst_n,
    input  wire signed [IN_WIDTH-1:0]    din,
    output reg  signed [OUT_WIDTH-1:0]   dout
);
    localparam CALC_WIDTH = IN_WIDTH + 20;

    wire signed [CALC_WIDTH-1:0] in_ext = {{ (CALC_WIDTH - IN_WIDTH){din[IN_WIDTH-1]} }, din};

    // Stage 1 Adders
    reg signed [CALC_WIDTH-1:0] r1; // (in << 1) + in = 3*in
    reg signed [CALC_WIDTH-1:0] r2; // -(in << 10) + (in << 7) = -896*in

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1 <= {CALC_WIDTH{1'b0}};
            r2 <= {CALC_WIDTH{1'b0}};
        end else begin
            r1 <= (in_ext <<< 1) + in_ext;
            r2 <= -(in_ext <<< 10) + (in_ext <<< 7);
        end
    end

    // Stage 2 Adder: (r1 << 15) + r2 = 98304*in - 896*in = 97408*in
    reg signed [CALC_WIDTH-1:0] prod;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            prod <= {CALC_WIDTH{1'b0}};
            dout <= {OUT_WIDTH{1'b0}};
        end else begin
            prod <= (r1 <<< 15) + r2;
            dout <= prod[13 +: OUT_WIDTH]; // Right shift by 13
        end
    end
endmodule


// -----------------------------------------------------------------------------
// Submodule C: Multiplier (alpha*delta)/K ~ -4688 / 8192
// Expression: -(2^3 + 1)*2^9 - (2^2 + 1)*2^4 = -4608 - 80 = -4688
// -----------------------------------------------------------------------------
module booth_submodule_c #(
    parameter IN_WIDTH  = 18,
    parameter OUT_WIDTH = 18
)(
    input  wire                          clk,
    input  wire                          rst_n,
    input  wire signed [IN_WIDTH-1:0]    din,
    output reg  signed [OUT_WIDTH-1:0]   dout
);
    localparam CALC_WIDTH = IN_WIDTH + 16;

    wire signed [CALC_WIDTH-1:0] in_ext = {{ (CALC_WIDTH - IN_WIDTH){din[IN_WIDTH-1]} }, din};

    // Stage 1 Adders
    reg signed [CALC_WIDTH-1:0] r1; // (in << 3) + in = 9*in
    reg signed [CALC_WIDTH-1:0] r2; // (in << 2) + in = 5*in

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1 <= {CALC_WIDTH{1'b0}};
            r2 <= {CALC_WIDTH{1'b0}};
        end else begin
            r1 <= (in_ext <<< 3) + in_ext;
            r2 <= (in_ext <<< 2) + in_ext;
        end
    end

    // Stage 2 Adder: -(r1 << 9) - (r2 << 4) = -4608*in - 80*in = -4688*in
    reg signed [CALC_WIDTH-1:0] prod;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            prod <= {CALC_WIDTH{1'b0}};
            dout <= {OUT_WIDTH{1'b0}};
        end else begin
            prod <= -(r1 <<< 9) - (r2 <<< 4);
            dout <= prod[13 +: OUT_WIDTH]; // Right shift by 13
        end
    end
endmodule


// -----------------------------------------------------------------------------
// Submodule D: Multiplier (alpha*beta*gamma*delta)/K ~ 219 / 8192
// Expression: 2^8 - 2^5 - (2^2 + 1) = 224 - 5 = 219
// -----------------------------------------------------------------------------
module booth_submodule_d #(
    parameter IN_WIDTH  = 18,
    parameter OUT_WIDTH = 18
)(
    input  wire                          clk,
    input  wire                          rst_n,
    input  wire signed [IN_WIDTH-1:0]    din,
    output reg  signed [OUT_WIDTH-1:0]   dout
);
    localparam CALC_WIDTH = IN_WIDTH + 14;

    wire signed [CALC_WIDTH-1:0] in_ext = {{ (CALC_WIDTH - IN_WIDTH){din[IN_WIDTH-1]} }, din};

    // Stage 1 Adders
    reg signed [CALC_WIDTH-1:0] r1; // (in << 8) - (in << 5) = 224*in
    reg signed [CALC_WIDTH-1:0] r2; // (in << 2) + in = 5*in

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1 <= {CALC_WIDTH{1'b0}};
            r2 <= {CALC_WIDTH{1'b0}};
        end else begin
            r1 <= (in_ext <<< 8) - (in_ext <<< 5);
            r2 <= (in_ext <<< 2) + in_ext;
        end
    end

    // Stage 2 Adder: r1 - r2 = 224*in - 5*in = 219*in
    reg signed [CALC_WIDTH-1:0] prod;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            prod <= {CALC_WIDTH{1'b0}};
            dout <= {OUT_WIDTH{1'b0}};
        end else begin
            prod <= r1 - r2;
            dout <= prod[13 +: OUT_WIDTH]; // Right shift by 13
        end
    end
endmodule


// -----------------------------------------------------------------------------
// Submodule E: Multiplier 1/(gamma*delta) ~ 20928 / 8192
// Expression: (2^2 + 1)*2^12 + 2^9 - 2^6 = 20480 + 448 = 20928
// -----------------------------------------------------------------------------
module booth_submodule_e #(
    parameter IN_WIDTH  = 18,
    parameter OUT_WIDTH = 18
)(
    input  wire                          clk,
    input  wire                          rst_n,
    input  wire signed [IN_WIDTH-1:0]    din,
    output reg  signed [OUT_WIDTH-1:0]   dout
);
    localparam CALC_WIDTH = IN_WIDTH + 18;

    wire signed [CALC_WIDTH-1:0] in_ext = {{ (CALC_WIDTH - IN_WIDTH){din[IN_WIDTH-1]} }, din};

    // Stage 1 Adders
    reg signed [CALC_WIDTH-1:0] r1; // (in << 2) + in = 5*in
    reg signed [CALC_WIDTH-1:0] r2; // (in << 9) - (in << 6) = 448*in

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1 <= {CALC_WIDTH{1'b0}};
            r2 <= {CALC_WIDTH{1'b0}};
        end else begin
            r1 <= (in_ext <<< 2) + in_ext;
            r2 <= (in_ext <<< 9) - (in_ext <<< 6);
        end
    end

    // Stage 2 Adder: (r1 << 12) + r2 = 20480*in + 448*in = 20928*in
    reg signed [CALC_WIDTH-1:0] prod;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            prod <= {CALC_WIDTH{1'b0}};
            dout <= {OUT_WIDTH{1'b0}};
        end else begin
            prod <= (r1 <<< 12) + r2;
            dout <= prod[13 +: OUT_WIDTH]; // Right shift by 13
        end
    end
endmodule


// -----------------------------------------------------------------------------
// Submodule F: Multiplier K^2/delta ~ 27904 / 8192
// Expression: 2^15 - 2^12 - 2^9 - 2^8 = 28672 - 768 = 27904
// -----------------------------------------------------------------------------
module booth_submodule_f #(
    parameter IN_WIDTH  = 18,
    parameter OUT_WIDTH = 18
)(
    input  wire                          clk,
    input  wire                          rst_n,
    input  wire signed [IN_WIDTH-1:0]    din,
    output reg  signed [OUT_WIDTH-1:0]   dout
);
    localparam CALC_WIDTH = IN_WIDTH + 18;

    wire signed [CALC_WIDTH-1:0] in_ext = {{ (CALC_WIDTH - IN_WIDTH){din[IN_WIDTH-1]} }, din};

    // Stage 1 Adders
    reg signed [CALC_WIDTH-1:0] r1; // (in << 15) - (in << 12) = 28672*in
    reg signed [CALC_WIDTH-1:0] r2; // (in << 9) + (in << 8) = 768*in

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1 <= {CALC_WIDTH{1'b0}};
            r2 <= {CALC_WIDTH{1'b0}};
        end else begin
            r1 <= (in_ext <<< 15) - (in_ext <<< 12);
            r2 <= (in_ext <<< 9) + (in_ext <<< 8);
        end
    end

    // Stage 2 Adder: r1 - r2 = 28672*in - 768*in = 27904*in
    reg signed [CALC_WIDTH-1:0] prod;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            prod <= {CALC_WIDTH{1'b0}};
            dout <= {OUT_WIDTH{1'b0}};
        end else begin
            prod <= r1 - r2;
            dout <= prod[13 +: OUT_WIDTH]; // Right shift by 13
        end
    end
endmodule

