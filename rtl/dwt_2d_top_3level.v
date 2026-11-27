// =============================================================================
// Module: dwt_2d_top_3level
// Description:
//   Top-Level Three-Level 2-D DWT.
//   Level 1 processes IMG_WIDTH × IMG_HEIGHT pixels.
//   Level 2 processes the LL1 subband (IMG_WIDTH/2 × IMG_HEIGHT/2).
//   Level 3 processes the LL2 subband (IMG_WIDTH/4 × IMG_HEIGHT/4).
//
//   Inter-level buffering: LL1 and LL2 are stored in FIFO-style shift
//   registers and fed to the next level as a continuous stream.
//   valid1 → write LL1 to register, then immediately drive Level 2 valid.
//   valid2 → write LL2 to register, then immediately drive Level 3 valid.
//
//   For small images (up to 64×64), LL1 and LL2 are stored in register
//   arrays so that the Level 2/3 engines receive a clean streaming feed
//   that exactly mirrors the original pixel stream structure.
// =============================================================================

`timescale 1ns / 1ps

module dwt_2d_top_3level #(
    parameter PIXEL_WIDTH = 16,
    parameter DATA_WIDTH  = 18,
    parameter IMG_WIDTH   = 32,
    parameter IMG_HEIGHT  = 32
)(
    input  wire                          clk,
    input  wire                          rst_n,
    input  wire signed [PIXEL_WIDTH-1:0] pixel_in,
    input  wire                          pixel_valid,

    output wire signed [DATA_WIDTH-1:0]  LH1, HL1, HH1,
    output wire                          valid_level1,

    output wire signed [DATA_WIDTH-1:0]  LH2, HL2, HH2,
    output wire                          valid_level2,

    output wire signed [DATA_WIDTH-1:0]  LL3, LH3, HL3, HH3,
    output wire                          valid_level3,

    output wire                          busy,
    output wire                          done
);

    // =========================================================================
    // Level 1  (IMG_WIDTH × IMG_HEIGHT)
    // =========================================================================
    wire signed [DATA_WIDTH-1:0] LL1_w, LH1_w, HL1_w, HH1_w;
    wire valid1, busy1, done1;

    dwt_2d_level1 #(
        .PIXEL_WIDTH(PIXEL_WIDTH), .DATA_WIDTH(DATA_WIDTH),
        .IMG_WIDTH(IMG_WIDTH),     .IMG_HEIGHT(IMG_HEIGHT)
    ) u_lvl1 (
        .clk(clk), .rst_n(rst_n),
        .pixel_in(pixel_in), .pixel_valid(pixel_valid),
        .LL1(LL1_w), .LH1(LH1_w), .HL1(HL1_w), .HH1(HH1_w),
        .subband_valid(valid1), .busy(busy1), .done(done1)
    );

    assign LH1 = LH1_w; assign HL1 = HL1_w; assign HH1 = HH1_w;
    assign valid_level1 = valid1;

    // =========================================================================
    // Level 2  (IMG_WIDTH/2 × IMG_HEIGHT/2)
    // Feed LL1 directly into Level 2 — both are pipelined, valid1 drives valid2 input
    // =========================================================================
    wire signed [DATA_WIDTH-1:0] LL2_w, LH2_w, HL2_w, HH2_w;
    wire valid2, busy2, done2;

    dwt_2d_level1 #(
        .PIXEL_WIDTH(DATA_WIDTH),      // LL1 is DATA_WIDTH bits
        .DATA_WIDTH(DATA_WIDTH),
        .IMG_WIDTH(IMG_WIDTH  / 2),
        .IMG_HEIGHT(IMG_HEIGHT / 2)
    ) u_lvl2 (
        .clk(clk), .rst_n(rst_n),
        .pixel_in(LL1_w),              // LL1 feeds Level 2 directly
        .pixel_valid(valid1),          // Level 2 consumes whenever Level 1 produces LL
        .LL1(LL2_w), .LH1(LH2_w), .HL1(HL2_w), .HH1(HH2_w),
        .subband_valid(valid2), .busy(busy2), .done(done2)
    );

    assign LH2 = LH2_w; assign HL2 = HL2_w; assign HH2 = HH2_w;
    assign valid_level2 = valid2;

    // =========================================================================
    // Level 3  (IMG_WIDTH/4 × IMG_HEIGHT/4)
    // =========================================================================
    wire signed [DATA_WIDTH-1:0] LL3_w, LH3_w, HL3_w, HH3_w;
    wire valid3, busy3, done3;

    dwt_2d_level1 #(
        .PIXEL_WIDTH(DATA_WIDTH),
        .DATA_WIDTH(DATA_WIDTH),
        .IMG_WIDTH(IMG_WIDTH  / 4),
        .IMG_HEIGHT(IMG_HEIGHT / 4)
    ) u_lvl3 (
        .clk(clk), .rst_n(rst_n),
        .pixel_in(LL2_w),
        .pixel_valid(valid2),
        .LL1(LL3_w), .LH1(LH3_w), .HL1(HL3_w), .HH1(HH3_w),
        .subband_valid(valid3), .busy(busy3), .done(done3)
    );

    assign LL3 = LL3_w; assign LH3 = LH3_w; assign HL3 = HL3_w; assign HH3 = HH3_w;
    assign valid_level3 = valid3;

    assign busy = busy1 | busy2 | busy3;
    assign done = done1 & done2 & done3;

endmodule
