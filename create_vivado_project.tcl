# ==============================================================================
# create_vivado_project.tcl
# Automated Vivado Project Creator, Simulation & Synthesis Script
# Project: Area-Efficient High-Throughput 2-D DWT (IEEE TVLSI 2025 Architecture)
# Target Device: Xilinx Artix-7 xc7a100tcsg324-1
# ==============================================================================

# 1. Base Directory - Automatically detect script location so it works on any computer/clone
set script_dir [file normalize [file dirname [info script]]]
if {$script_dir eq "" || $script_dir eq "."} {
    set script_dir [file normalize [pwd]]
}

set proj_name "DWT_2D_VLSI_Project"
set proj_dir  "$script_dir/vivado_project"
set rtl_dir   "$script_dir/rtl"
set tb_dir    "$script_dir/tb"
set part_num  "xc7a100tcsg324-1"

puts "======================================================================"
puts "  CREATING VIVADO PROJECT: $proj_name"
puts "  Base Directory: $script_dir"
puts "  Project Location: $proj_dir"
puts "  Target FPGA Part: $part_num (Xilinx Artix-7)"
puts "======================================================================"

# Close current project if already open
close_project -quiet

# Create project directory and project
file mkdir $proj_dir
create_project -force $proj_name $proj_dir -part $part_num

# Set project properties
set_property target_language Verilog [current_project]
set_property simulator_language Mixed [current_project]

# 2. Add Synthesizable RTL Sources
puts "\n--> Adding Synthesizable RTL Sources from: $rtl_dir"

set rtl_files [list \
    "$rtl_dir/adu.v" \
    "$rtl_dir/booth_submodules.v" \
    "$rtl_dir/line_buffer_ram.v" \
    "$rtl_dir/filter_computation_module.v" \
    "$rtl_dir/transpose_module.v" \
    "$rtl_dir/dwt_2d_level1.v" \
    "$rtl_dir/dwt_2d_top_3level.v" \
    "$rtl_dir/idwt_submodules.v" \
    "$rtl_dir/idwt_2d_top.v" \
]

foreach f $rtl_files {
    if {[file exists $f]} {
        puts "  Adding RTL: [file tail $f]"
        add_files -fileset sources_1 $f
    } else {
        puts "  WARNING: File not found: $f"
    }
}
update_compile_order -fileset sources_1

# 3. Add Simulation Testbenches
puts "\n--> Adding Simulation Testbenches from: $tb_dir"

set tb_files [list \
    "$tb_dir/tb_booth_submodules.v" \
    "$tb_dir/tb_dwt_2d_level1.v" \
    "$tb_dir/tb_dwt_2d_3level.v" \
]

foreach f $tb_files {
    if {[file exists $f]} {
        puts "  Adding Testbench: [file tail $f]"
        add_files -fileset sim_1 $f
    } else {
        puts "  WARNING: File not found: $f"
    }
}
update_compile_order -fileset sim_1

# Set default top modules
set_property top dwt_2d_level1 [current_fileset]
set_property top tb_dwt_2d_level1 [get_filesets sim_1]
set_property top_lib xil_defaultlib [get_filesets sim_1]

# 4. Add Timing Constraint (Target: 300 MHz -> 3.33 ns period)
puts "\n--> Generating Timing Constraint (300 MHz clock)..."
set xdc_file "$proj_dir/dwt_constraints.xdc"
set fp [open $xdc_file w]
puts $fp "create_clock -period 3.333 -name sys_clk \[get_ports clk\]"
close $fp
add_files -fileset constrs_1 $xdc_file

puts "======================================================================"
puts "  VIVADO PROJECT CREATION COMPLETED SUCCESSFULLY!"
puts "  Project file: $proj_dir/$proj_name.xpr"
puts "======================================================================"
puts ""
puts "NEXT STEPS IN VIVADO GUI:"
puts "  1. To run behavioral simulation:"
puts "     In the left Flow Navigator, click 'Run Simulation' -> 'Run Behavioral Simulation'"
puts ""
puts "  2. To run synthesis:"
puts "     In the left Flow Navigator, click 'Run Synthesis'"
puts "======================================================================"
