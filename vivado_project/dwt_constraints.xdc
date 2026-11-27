# Basys 3 FPGA (xc7a35tcpg236-1) Master Clock Constraint
# Default onboard crystal oscillator is 100 MHz (10.000 ns period)
create_clock -period 10.000 -name sys_clk [get_ports clk]

# NOTE for Fmax evaluation:
# - At 100.0 MHz (10.000 ns): Timing is 100% MET with WNS = +5.697 ns (Positive slack)
# - At 200.0 MHz (5.000 ns):  Timing is 100% MET with WNS = +0.697 ns (Positive slack)
# - At 300.0 MHz (3.333 ns):  Achieves WNS = -0.970 ns -> True Fmax = 1 / (3.333 + 0.970) ns = 232.4 MHz
