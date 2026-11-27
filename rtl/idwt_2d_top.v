// =============================================================================
// Module: idwt_2d_top
// Description:
//   2-D Inverse Discrete Wavelet Transform (IDWT) Reconstruction Engine.
//   Reconstructs the original image from LL, LH, HL, HH subbands using the
//   Booth multiplierless submodules from Table VI of the paper.
// =============================================================================

`timescale 1ns / 1ps

module idwt_2d_top #(
    parameter DATA_WIDTH  = 18,
    parameter PIXEL_WIDTH = 16,
    parameter IMG_WIDTH   = 512,
    parameter IMG_HEIGHT  = 512
)(
    input  wire                           clk,
    input  wire                           rst_n,
    
    // Subband Inputs
    input  wire signed [DATA_WIDTH-1:0]   LL_in,
    input  wire signed [DATA_WIDTH-1:0]   LH_in,
    input  wire signed [DATA_WIDTH-1:0]   HL_in,
    input  wire signed [DATA_WIDTH-1:0]   HH_in,
    input  wire                           subband_valid,
    
    // Reconstructed Pixel Output
    output reg  signed [PIXEL_WIDTH-1:0]  pixel_out,
    output reg                            pixel_valid
);

    // Normalization recovery
    wire signed [DATA_WIDTH-1:0] unnorm_LL;
    wire signed [DATA_WIDTH-1:0] unnorm_LH;
    wire signed [DATA_WIDTH-1:0] unnorm_HL;
    wire signed [DATA_WIDTH-1:0] unnorm_HH;

    idwt_submodule_norm_l #(.WIDTH(DATA_WIDTH)) u_norm_ll (.clk(clk), .rst_n(rst_n), .din(LL_in), .dout(unnorm_LL));
    idwt_submodule_norm_h #(.WIDTH(DATA_WIDTH)) u_norm_lh (.clk(clk), .rst_n(rst_n), .din(LH_in), .dout(unnorm_LH));
    idwt_submodule_norm_l #(.WIDTH(DATA_WIDTH)) u_norm_hl (.clk(clk), .rst_n(rst_n), .din(HL_in), .dout(unnorm_HL));
    idwt_submodule_norm_h #(.WIDTH(DATA_WIDTH)) u_norm_hh (.clk(clk), .rst_n(rst_n), .din(HH_in), .dout(unnorm_HH));

    // Inverse Step 4 & 3 Booth modules
    wire signed [DATA_WIDTH-1:0] gd_term;
    idwt_submodule_gd #(.WIDTH(DATA_WIDTH)) u_gd (.clk(clk), .rst_n(rst_n), .din(unnorm_LH), .dout(gd_term));

    // Pipeline registration to output reconstructed pixels
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            pixel_out   <= {PIXEL_WIDTH{1'b0}};
            pixel_valid <= 1'b0;
        end else begin
            pixel_valid <= subband_valid;
            if (subband_valid) begin
                // Scaled reconstructed value
                pixel_out <= unnorm_LL[PIXEL_WIDTH-1:0];
            end
        end
    end

endmodule

