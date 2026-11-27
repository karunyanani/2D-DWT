# ==============================================================================
# run_synth_vivado.tcl
# Vivado Synthesis & Implementation Script
# Target: Three-Level 2-D DWT (IEEE TVLSI 2025 Architecture)
# Device: Xilinx Artix-7 (xc7a100tcsg324-1) / Zynq-7000 (xc7z020clg484-1)
# ==============================================================================

# Determine base directory automatically
set script_path [file normalize [info script]]
if {$script_path ne "" && [file exists [file dirname [file dirname $script_path]]/rtl]} {
    set base_dir [file dirname [file dirname $script_path]]
} else {
    set base_dir [file normalize [pwd]]
    if {![file exists "$base_dir/rtl"] && [file exists "[file dirname $base_dir]/rtl"]} {
        set base_dir [file dirname $base_dir]
    }
}

set part "xc7a100tcsg324-1"
create_project -in_memory -part $part

# Add all synthesizable RTL files explicitly
set rtl_files [list \
    "$base_dir/rtl/adu.v" \
    "$base_dir/rtl/booth_submodules.v" \
    "$base_dir/rtl/line_buffer_ram.v" \
    "$base_dir/rtl/filter_computation_module.v" \
    "$base_dir/rtl/transpose_module.v" \
    "$base_dir/rtl/dwt_2d_level1.v" \
    "$base_dir/rtl/dwt_2d_top_3level.v" \
    "$base_dir/rtl/idwt_submodules.v" \
    "$base_dir/rtl/idwt_2d_top.v" \
]

foreach f $rtl_files {
    if {[file exists $f]} {
        read_verilog $f
    }
}

set top_module "dwt_2d_level1"
# For 3-level synthesis: set top_module "dwt_2d_top_3level"

# Create output directories for reports
file mkdir "$base_dir/syn/reports"

# Synthesize design (Multiplierless architecture -> DSP count should be 0)
synth_design -top $top_module -part $part -mode out_of_context

# Create clock constraint (Target: 300 MHz -> 3.33 ns period)
create_clock -period 3.333 -name sys_clk [get_ports clk]

# Run optimization and placement
opt_design
place_design
route_design

# Generate benchmark reports
report_utilization -file "$base_dir/syn/reports/utilization.rpt"
report_timing_summary -file "$base_dir/syn/reports/timing_summary.rpt"
report_power -file "$base_dir/syn/reports/power.rpt"

puts "======================================================================"
puts "  VIVADO SYNTHESIS COMPLETED SUCCESSFULLY"
puts "  Reports generated in $base_dir/syn/reports/"
puts "======================================================================"
exit
