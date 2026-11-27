// =============================================================================
// Module: filter_computation_module
// Description:
//   1-D Filter Computation Engine implementing Equations (2a) to (2h).
//   Utilizes the 6 Booth multiplierless submodules (A, B, C, D, E, F) and ADUs.
//   Supports both Column Filtering (with external RAM line buffers) and
//   Row Filtering (with single-depth register buffers).
//   Critical Path Delay: Ta (single adder delay).
// =============================================================================

`timescale 1ns / 1ps

module filter_computation_module #(
    parameter DATA_WIDTH = 18
)(
    input  wire                          clk,
    input  wire                          rst_n,
    input  wire                          valid_in,
    input  wire                          is_col_filter,   // 1: column filter, 0: row filter
    input  wire                          boundary_first,  // n == 0 boundary flag
    input  wire                          boundary_last,   // n == N/2 - 1 boundary flag
    
    // Three-input pixel stream
    input  wire signed [DATA_WIDTH-1:0]  x_even_curr,     // x(2n)
    input  wire signed [DATA_WIDTH-1:0]  x_odd,           // x(2n+1)
    input  wire signed [DATA_WIDTH-1:0]  x_even_next,     // x(2n+2)
    
    // RAM Interface (for column filter)
    input  wire [50:0]                   ram_rdata,       // [50:33] y_odd/a, [32:18] y_even_gd/K, [17:0] H_d/K
    output wire [50:0]                   ram_wdata,
    output reg                           ram_we,
    
    // Outputs
    output reg  signed [DATA_WIDTH-1:0]  L_out,           // (1/K)*L(2n-2)
    output reg  signed [DATA_WIDTH-1:0]  H_out,           // K*H(2n-1)
    output reg                           valid_out
);

    // -------------------------------------------------------------------------
    // Unpack RAM read data
    // -------------------------------------------------------------------------
    wire signed [17:0] ram_y_odd_div_a      = ram_rdata[50:33];
    wire signed [14:0] ram_y_even_gd_div_K  = ram_rdata[32:18];
    wire signed [17:0] ram_H_d_div_K        = ram_rdata[17:0];

    // Internal 1-depth registers for Row Filtering
    reg signed [17:0] buf_y_odd_div_a;
    reg signed [14:0] buf_y_even_gd_div_K;
    reg signed [17:0] buf_H_d_div_K;

    // Intermediate variables selection: from RAM (col) or from buffer (row)
    wire signed [17:0] prev_y_odd_div_a     = is_col_filter ? ram_y_odd_div_a     : buf_y_odd_div_a;
    wire signed [14:0] prev_y_even_gd_div_K = is_col_filter ? ram_y_even_gd_div_K : buf_y_even_gd_div_K;
    wire signed [17:0] prev_H_d_div_K       = is_col_filter ? ram_H_d_div_K       : buf_H_d_div_K;

    // -------------------------------------------------------------------------
    // (2a) (1/alpha)*y(2n+1) = (1/alpha)*x(2n+1) + x(2n) + x(2n+2)
    // -------------------------------------------------------------------------
    wire signed [DATA_WIDTH-1:0] term_a_out;
    booth_submodule_a #(.IN_WIDTH(DATA_WIDTH), .OUT_WIDTH(DATA_WIDTH)) u_sub_a (
        .clk(clk), .rst_n(rst_n), .din(x_odd), .dout(term_a_out)
    );

    // Pipeline delay registers for x(2n) + x(2n+2)
    reg signed [DATA_WIDTH-1:0] x_sum_stage1;
    reg signed [DATA_WIDTH-1:0] x_sum_stage2;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            x_sum_stage1 <= {DATA_WIDTH{1'b0}};
            x_sum_stage2 <= {DATA_WIDTH{1'b0}};
        end else begin
            x_sum_stage1 <= x_even_curr + (boundary_last ? x_even_curr : x_even_next);
            x_sum_stage2 <= x_sum_stage1;
        end
    end

    // Adder 2a: combines term_a_out + x_sum_stage2
    reg signed [DATA_WIDTH-1:0] y_odd_div_a_curr;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            y_odd_div_a_curr <= {DATA_WIDTH{1'b0}};
        else
            y_odd_div_a_curr <= term_a_out + x_sum_stage2;
    end

    // -------------------------------------------------------------------------
    // (2b) (1/alphabeta)*y(2n) = (1/alphabeta)*x(2n) + (1/alpha)*y(2n-1) + (1/alpha)*y(2n+1)
    // -------------------------------------------------------------------------
    // Delay x(2n) to match submodule A latency
    reg signed [DATA_WIDTH-1:0] x_even_d1, x_even_d2;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            x_even_d1 <= {DATA_WIDTH{1'b0}};
            x_even_d2 <= {DATA_WIDTH{1'b0}};
        end else begin
            x_even_d1 <= x_even_curr;
            x_even_d2 <= x_even_d1;
        end
    end

    wire signed [DATA_WIDTH-1:0] term_b_out;
    booth_submodule_b #(.IN_WIDTH(DATA_WIDTH), .OUT_WIDTH(DATA_WIDTH)) u_sub_b (
        .clk(clk), .rst_n(rst_n), .din(x_even_d2), .dout(term_b_out)
    );

    // Adder 2b
    reg signed [DATA_WIDTH-1:0] y_even_div_ab;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            y_even_div_ab <= {DATA_WIDTH{1'b0}};
        end else begin
            y_even_div_ab <= term_b_out + prev_y_odd_div_a + y_odd_div_a_curr;
        end
    end

    // -------------------------------------------------------------------------
    // (2c) (gamma*delta/K)*y(2n) = (1/alphabeta)*y(2n) * (alphabeta*gamma*delta/K) [Submodule D]
    // -------------------------------------------------------------------------
    wire signed [14:0] y_even_gd_div_K_curr;
    booth_submodule_d #(.IN_WIDTH(DATA_WIDTH), .OUT_WIDTH(15)) u_sub_d (
        .clk(clk), .rst_n(rst_n), .din(y_even_div_ab), .dout(y_even_gd_div_K_curr)
    );

    // -------------------------------------------------------------------------
    // (2d) (delta/K)*y(2n-1) = (1/alpha)*y(2n-1) * (alpha*delta/K) [Submodule C]
    // -------------------------------------------------------------------------
    wire signed [DATA_WIDTH-1:0] y_odd_d_div_K;
    booth_submodule_c #(.IN_WIDTH(18), .OUT_WIDTH(DATA_WIDTH)) u_sub_c (
        .clk(clk), .rst_n(rst_n), .din(prev_y_odd_div_a), .dout(y_odd_d_div_K)
    );

    // -------------------------------------------------------------------------
    // (2e) (1/K)*y(2n-2) = (gamma*delta/K)*y(2n) * (1/gamma*delta) [Submodule E]
    // FIX: Matches MATLAB dwt2_paper_fixed.m line 95:
    //   y_even_div_K(n) = booth_mult_matlab(y_even_gd_div_K(n), 'E')
    //   i.e. E is applied to the CURRENT y_even_gd_K[n], NOT the previous one.
    // -------------------------------------------------------------------------
    wire signed [DATA_WIDTH-1:0] y_even_div_K;
    booth_submodule_e #(.IN_WIDTH(15), .OUT_WIDTH(DATA_WIDTH)) u_sub_e (
        .clk(clk), .rst_n(rst_n), .din(y_even_gd_div_K_curr), .dout(y_even_div_K)
    );

    // -------------------------------------------------------------------------
    // (2f) (delta/K)*H(2n-1) = (gamma*delta/K)*y(2n-2) + (gamma*delta/K)*y(2n) + (delta/K)*y(2n-1)
    // -------------------------------------------------------------------------
    reg signed [DATA_WIDTH-1:0] H_d_div_K_curr;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            H_d_div_K_curr <= {DATA_WIDTH{1'b0}};
        end else begin
            H_d_div_K_curr <= prev_y_even_gd_div_K + y_even_gd_div_K_curr + y_odd_d_div_K;
        end
    end

    // -------------------------------------------------------------------------
    // (2g) (1/K)*L(2n-2) = (delta/K)*H(2n-3) + (delta/K)*H(2n-1) + (1/K)*y(2n-2)
    // -------------------------------------------------------------------------
    reg signed [DATA_WIDTH-1:0] L_calc;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            L_calc <= {DATA_WIDTH{1'b0}};
        end else begin
            L_calc <= prev_H_d_div_K + H_d_div_K_curr + y_even_div_K;
        end
    end

    // -------------------------------------------------------------------------
    // (2h) K*H(2n-1) = (delta/K)*H(2n-1) * (K^2/delta) [Submodule F]
    // -------------------------------------------------------------------------
    wire signed [DATA_WIDTH-1:0] H_calc;
    booth_submodule_f #(.IN_WIDTH(DATA_WIDTH), .OUT_WIDTH(DATA_WIDTH)) u_sub_f (
        .clk(clk), .rst_n(rst_n), .din(H_d_div_K_curr), .dout(H_calc)
    );

    // -------------------------------------------------------------------------
    // Pack RAM Write Data (51 bits total):
    //   [50:33] = y_odd_div_a_curr    (18 bits)
    //   [32:18] = y_even_gd_div_K_curr (15 bits)
    //   [17:0]  = H_d_div_K_curr      (18 bits)
    //   Total: 18 + 15 + 18 = 51 bits  (matches Table I of the paper)
    // -------------------------------------------------------------------------
    assign ram_wdata = {y_odd_div_a_curr,              // [50:33] 18b
                        y_even_gd_div_K_curr,          // [32:18] 15b
                        H_d_div_K_curr};               // [17:0]  18b

    // Buffer updates for row filter
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            buf_y_odd_div_a     <= 18'd0;
            buf_y_even_gd_div_K <= 15'd0;
            buf_H_d_div_K       <= 18'd0;
        end else if (!is_col_filter) begin
            buf_y_odd_div_a     <= y_odd_div_a_curr;
            buf_y_even_gd_div_K <= y_even_gd_div_K_curr;
            buf_H_d_div_K       <= H_d_div_K_curr;
        end
    end

    // Pipeline valid shift register
    reg [7:0] valid_pipe;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            valid_pipe <= 8'd0;
            valid_out  <= 1'b0;
            L_out      <= {DATA_WIDTH{1'b0}};
            H_out      <= {DATA_WIDTH{1'b0}};
            ram_we     <= 1'b0;
        end else begin
            valid_pipe <= {valid_pipe[6:0], valid_in};
            ram_we     <= valid_pipe[2];
            valid_out  <= valid_pipe[6];
            L_out      <= L_calc;
            H_out      <= H_calc;
        end
    end

endmodule

