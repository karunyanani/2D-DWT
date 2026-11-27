// =============================================================================
// Module: line_buffer_ram
// Description:
//   Synchronous Dual-Port Line Buffer RAM for intermediate DWT variables.
//   As specified in Section II-A and Table I of the paper:
//     Stores:
//       - RAM 1: y(2n-1)/alpha          (18 bits)
//       - RAM 2: gamma*delta*y(2n-2)/K  (15 bits)
//       - RAM 3: delta*H(2n-3)/K        (18 bits)
//     Total bit width: 51 bits.
// =============================================================================

`timescale 1ns / 1ps

module line_buffer_ram #(
    parameter DATA_WIDTH = 51,
    parameter DEPTH      = 512,
    parameter ADDR_WIDTH = 9
)(
    input  wire                   clk,
    input  wire                   rst_n,
    input  wire                   we,
    input  wire [ADDR_WIDTH-1:0]  waddr,
    input  wire [DATA_WIDTH-1:0]  din,
    input  wire [ADDR_WIDTH-1:0]  raddr,
    output reg  [DATA_WIDTH-1:0]  dout
);

    // Memory array inferred as BRAM / Distributed RAM by Vivado
    reg [DATA_WIDTH-1:0] mem [0:DEPTH-1];

    // Initial power-on reset for clean simulation (synthesizable in Vivado)
    integer i;
    initial begin
        for (i = 0; i < DEPTH; i = i + 1) begin
            mem[i] = {DATA_WIDTH{1'b0}};
        end
        dout = {DATA_WIDTH{1'b0}};
    end

    always @(posedge clk) begin
        if (we) begin
            mem[waddr] <= din;
        end
        dout <= mem[raddr];
    end

endmodule
