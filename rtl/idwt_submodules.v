// =============================================================================
// Module: idwt_submodules
// Description:
//   Booth-approximated IDWT computation submodules based on Table VI of the paper.
//   Multipliers for 9/7 Wavelet IDWT:
//     - 1/(alpha*beta*gamma*K)       ~  89088 / 8192
//     - K/(alpha*beta*gamma*delta)   ~ 307200 / 8192
//     - gamma*delta                  ~   3199 / 8192
//     - beta*gamma                   ~   -384 / 8192
//     - alpha*beta                   ~    688 / 8192
//     - alpha                        ~ -13056 / 8192
//   Each uses 2-stage pipelined addition and shifts.
// =============================================================================

`timescale 1ns / 1ps

// 1/(alpha*beta*gamma*K) ~ 89088
module idwt_submodule_norm_h #(parameter WIDTH = 18)(
    input  wire                     clk,
    input  wire                     rst_n,
    input  wire signed [WIDTH-1:0]  din,
    output reg  signed [WIDTH-1:0]  dout
);
    wire signed [39:0] ext = {{ (40-WIDTH){din[WIDTH-1]} }, din};
    reg signed [39:0] r1, r2, prod;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1   <= 40'd0;
            r2   <= 40'd0;
            prod <= 40'd0;
            dout <= {WIDTH{1'b0}};
        end else begin
            r1   <= (ext <<< 2) + ext;
            r2   <= (ext <<< 3) - ext;
            prod <= (r1 <<< 14) + (r2 <<< 10);
            dout <= prod[13 +: WIDTH];
        end
    end
endmodule

// K/(alpha*beta*gamma*delta) ~ 307200
module idwt_submodule_norm_l #(parameter WIDTH = 18)(
    input  wire                     clk,
    input  wire                     rst_n,
    input  wire signed [WIDTH-1:0]  din,
    output reg  signed [WIDTH-1:0]  dout
);
    wire signed [39:0] ext = {{ (40-WIDTH){din[WIDTH-1]} }, din};
    reg signed [39:0] r1, r2, prod;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1   <= 40'd0;
            r2   <= 40'd0;
            prod <= 40'd0;
            dout <= {WIDTH{1'b0}};
        end else begin
            r1   <= (ext <<< 2) + ext;
            r2   <= (ext <<< 2) + ext;
            prod <= (r1 <<< 16) - (r2 <<< 12);
            dout <= prod[13 +: WIDTH];
        end
    end
endmodule

// gamma*delta ~ 3199
module idwt_submodule_gd #(parameter WIDTH = 18)(
    input  wire                     clk,
    input  wire                     rst_n,
    input  wire signed [WIDTH-1:0]  din,
    output reg  signed [WIDTH-1:0]  dout
);
    wire signed [39:0] ext = {{ (40-WIDTH){din[WIDTH-1]} }, din};
    reg signed [39:0] r1, r2, prod;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1   <= 40'd0;
            r2   <= 40'd0;
            prod <= 40'd0;
            dout <= {WIDTH{1'b0}};
        end else begin
            r1   <= (ext <<< 2) - ext;
            r2   <= (ext <<< 7) - ext;
            prod <= (r1 <<< 10) + r2;
            dout <= prod[13 +: WIDTH];
        end
    end
endmodule

// beta*gamma ~ -384
module idwt_submodule_bg #(parameter WIDTH = 18)(
    input  wire                     clk,
    input  wire                     rst_n,
    input  wire signed [WIDTH-1:0]  din,
    output reg  signed [WIDTH-1:0]  dout
);
    wire signed [39:0] ext = {{ (40-WIDTH){din[WIDTH-1]} }, din};
    reg signed [39:0] r1, prod;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1   <= 40'd0;
            prod <= 40'd0;
            dout <= {WIDTH{1'b0}};
        end else begin
            r1   <= (ext <<< 1) + ext;
            prod <= -(r1 <<< 7);
            dout <= prod[13 +: WIDTH];
        end
    end
endmodule

// alpha*beta ~ 688
module idwt_submodule_ab #(parameter WIDTH = 18)(
    input  wire                     clk,
    input  wire                     rst_n,
    input  wire signed [WIDTH-1:0]  din,
    output reg  signed [WIDTH-1:0]  dout
);
    wire signed [39:0] ext = {{ (40-WIDTH){din[WIDTH-1]} }, din};
    reg signed [39:0] r1, r2, prod;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1   <= 40'd0;
            r2   <= 40'd0;
            prod <= 40'd0;
            dout <= {WIDTH{1'b0}};
        end else begin
            r1   <= (ext <<< 2) - ext;
            r2   <= (ext <<< 2) + ext;
            prod <= (r1 <<< 8) - (r2 <<< 4);
            dout <= prod[13 +: WIDTH];
        end
    end
endmodule

// alpha ~ -13056
module idwt_submodule_a #(parameter WIDTH = 18)(
    input  wire                     clk,
    input  wire                     rst_n,
    input  wire signed [WIDTH-1:0]  din,
    output reg  signed [WIDTH-1:0]  dout
);
    wire signed [39:0] ext = {{ (40-WIDTH){din[WIDTH-1]} }, din};
    reg signed [39:0] r1, prod;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            r1   <= 40'd0;
            prod <= 40'd0;
            dout <= {WIDTH{1'b0}};
        end else begin
            r1   <= (ext <<< 1) + ext;
            prod <= -(r1 <<< 12) - (r1 <<< 8);
            dout <= prod[13 +: WIDTH];
        end
    end
endmodule

