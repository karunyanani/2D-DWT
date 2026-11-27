// =============================================================================
// Module: adu (Arithmetic Data Unit)
// Description:
//   Core building block of the area-efficient DWT architecture.
//   As defined in Section III-D and Fig. 8 of the paper:
//   Consists of an adder/subtractor and a D flip-flop pipeline register.
//   In Level J (J = 1, 2, 3), multiplexers allow folding and resource reuse.
//   - Level 1: Direct 1-cycle latency (Ta CPD), fully expanded.
//   - Level 2: 2-to-1 MUX for intra/inter-module folding.
//   - Level 3: 4-to-1 MUX for 4-cycle folding.
// =============================================================================

`timescale 1ns / 1ps

module adu #(
    parameter WIDTH = 24,
    parameter LEVEL = 1      // 1: no MUX, 2: 2-to-1 MUX, 3: 4-to-1 MUX
)(
    input  wire                   clk,
    input  wire                   rst_n,
    input  wire                   sub,      // 0: Add, 1: Subtract
    input  wire [1:0]             sel,      // Modulo-2^(J-1) counter selection
    // Level inputs (up to 4 inputs for Level 3)
    input  wire signed [WIDTH-1:0] in_a0,
    input  wire signed [WIDTH-1:0] in_a1,
    input  wire signed [WIDTH-1:0] in_a2,
    input  wire signed [WIDTH-1:0] in_a3,
    input  wire signed [WIDTH-1:0] in_b0,
    input  wire signed [WIDTH-1:0] in_b1,
    input  wire signed [WIDTH-1:0] in_b2,
    input  wire signed [WIDTH-1:0] in_b3,
    // Output registered
    output reg  signed [WIDTH-1:0] out_q
);

    reg signed [WIDTH-1:0] mux_a;
    reg signed [WIDTH-1:0] mux_b;
    wire signed [WIDTH-1:0] sum;

    // Multiplexer selection based on folding level
    always @(*) begin
        if (LEVEL == 1) begin
            mux_a = in_a0;
            mux_b = in_b0;
        end else if (LEVEL == 2) begin
            mux_a = sel[0] ? in_a1 : in_a0;
            mux_b = sel[0] ? in_b1 : in_b0;
        end else begin // LEVEL == 3
            case (sel)
                2'b00: begin mux_a = in_a0; mux_b = in_b0; end
                2'b01: begin mux_a = in_a1; mux_b = in_b1; end
                2'b10: begin mux_a = in_a2; mux_b = in_b2; end
                default: begin mux_a = in_a3; mux_b = in_b3; end
            endcase
        end
    end

    // Single Adder computation: Critical Path Delay = Ta
    assign sum = sub ? (mux_a - mux_b) : (mux_a + mux_b);

    // Pipeline D flip-flop register
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            out_q <= {WIDTH{1'b0}};
        end else begin
            out_q <= sum;
        end
    end

endmodule

