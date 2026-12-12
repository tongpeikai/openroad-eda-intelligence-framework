# Real OpenROAD 26Q2 library/database probe; no synthesis is required.
read_lef $::env(ORFS_TECH_LEF)
read_liberty $::env(ORFS_LIB)
puts "LIB_CELL_COLLECTION=[llength [get_lib_cells *]]"
exit
