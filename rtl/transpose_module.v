// =============================================================================
// Module: transpose_module
// Description:
//   Transposition Memory Unit connecting Column Filter and Row Filter.
//   As described in Section III-A & III-B:
//   Adjusts the timing of intermediate L and H components from the Column
//   filter so they can be processed row-wise by the Row filter.
//   Uses dual-bank ping-pong memory for continuous throughput.
//   Parameterized by BLOCK_SIZE (e.g. 16 for Level 1, 8 for Level 2, 4 for Level 3).
// =============================================================================

`timescale 1ns / 1ps

module transpose_module #(
    parameter DATA_WIDTH = 18,
    parameter BLOCK_SIZE = 16   // BxB block transposition (B = IMG_WIDTH / 2)
)(
    input  wire                          clk,
    input  wire                          rst_n,
    
    // Write interface (from Column filter)
    input  wire                          wr_valid,
    input  wire signed [DATA_WIDTH-1:0]  din_L,
    input  wire signed [DATA_WIDTH-1:0]  din_H,
    
    // Read interface (to Row filter)
    input  wire                          rd_ready,
    output reg                           rd_valid,
    output reg  signed [DATA_WIDTH-1:0]  dout_L,
    output reg  signed [DATA_WIDTH-1:0]  dout_H
);

    localparam NUM_WORDS = BLOCK_SIZE * BLOCK_SIZE;

    // Dual bank memory for ping-pong operation
    reg [DATA_WIDTH-1:0] mem_L0 [0:NUM_WORDS-1];
    reg [DATA_WIDTH-1:0] mem_H0 [0:NUM_WORDS-1];
    reg [DATA_WIDTH-1:0] mem_L1 [0:NUM_WORDS-1];
    reg [DATA_WIDTH-1:0] mem_H1 [0:NUM_WORDS-1];

    reg bank_sel; // 0: write bank 0 / read bank 1; 1: write bank 1 / read bank 0
    reg [9:0] wr_col, wr_row;
    reg [9:0] rd_col, rd_row;

    wire [15:0] wr_addr = wr_col * BLOCK_SIZE + wr_row;
    wire [15:0] rd_addr = rd_row * BLOCK_SIZE + rd_col; // Transposed read!

    // Power-on initialization to eliminate 'X' in Vivado simulation
    integer i;
    initial begin
        for (i = 0; i < NUM_WORDS; i = i + 1) begin
            mem_L0[i] = {DATA_WIDTH{1'b0}};
            mem_H0[i] = {DATA_WIDTH{1'b0}};
            mem_L1[i] = {DATA_WIDTH{1'b0}};
            mem_H1[i] = {DATA_WIDTH{1'b0}};
        end
        dout_L = {DATA_WIDTH{1'b0}};
        dout_H = {DATA_WIDTH{1'b0}};
        rd_valid = 1'b0;
        // bank_has_data and block_read_done are reset-only regs; initialised via rst_n
    end

    // Write process: column sweeps first, then row
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            wr_col   <= 10'd0;
            wr_row   <= 10'd0;
            bank_sel <= 1'b0;
        end else if (wr_valid) begin
            if (bank_sel == 1'b0) begin
                mem_L0[wr_addr] <= din_L;
                mem_H0[wr_addr] <= din_H;
            end else begin
                mem_L1[wr_addr] <= din_L;
                mem_H1[wr_addr] <= din_H;
            end

            if (wr_row == BLOCK_SIZE - 1) begin
                wr_row <= 10'd0;
                if (wr_col == BLOCK_SIZE - 1) begin
                    wr_col   <= 10'd0;
                    bank_sel <= ~bank_sel; // Switch ping-pong banks
                end else begin
                    wr_col <= wr_col + 1'b1;
                end
            end else begin
                wr_row <= wr_row + 1'b1;
            end
        end
    end

    // Read process: reads transposed row-by-row
    // FIX: bank_has_data is cleared once a full block has been read out,
    //      preventing the read pointer from free-running into the next bank.
    reg bank_has_data;
    reg block_read_done;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rd_col        <= 10'd0;
            rd_row        <= 10'd0;
            rd_valid      <= 1'b0;
            dout_L        <= {DATA_WIDTH{1'b0}};
            dout_H        <= {DATA_WIDTH{1'b0}};
            bank_has_data <= 1'b0;
            block_read_done <= 1'b0;
        end else begin
            // Assert bank_has_data when write side finishes a full block
            if (wr_col == BLOCK_SIZE - 1 && wr_row == BLOCK_SIZE - 1 && wr_valid)
                bank_has_data <= 1'b1;

            // Clear bank_has_data when read side finishes draining the block
            if (block_read_done)
                bank_has_data <= 1'b0;

            block_read_done <= 1'b0;  // pulse for one cycle only

            if (bank_has_data && rd_ready) begin
                rd_valid <= 1'b1;
                // Read from the bank that is NOT currently being written
                if (bank_sel == 1'b0) begin
                    dout_L <= mem_L1[rd_addr];
                    dout_H <= mem_H1[rd_addr];
                end else begin
                    dout_L <= mem_L0[rd_addr];
                    dout_H <= mem_H0[rd_addr];
                end

                if (rd_col == BLOCK_SIZE - 1) begin
                    rd_col <= 10'd0;
                    if (rd_row == BLOCK_SIZE - 1) begin
                        rd_row          <= 10'd0;
                        block_read_done <= 1'b1;  // signal block drain complete
                    end else begin
                        rd_row <= rd_row + 1'b1;
                    end
                end else begin
                    rd_col <= rd_col + 1'b1;
                end
            end else begin
                rd_valid <= 1'b0;
            end
        end
    end

endmodule
