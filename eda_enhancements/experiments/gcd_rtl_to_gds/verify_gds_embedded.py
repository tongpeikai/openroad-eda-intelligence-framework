import os
import pya

path = os.path.join(os.getcwd(), "flow/results/nangate45/gcd/base/6_final.gds")
layout = pya.Layout()
layout.read(path)
tops = [cell.name for cell in layout.top_cells()]
empty = [cell.name for cell in layout.each_cell() if cell.is_empty()]
print("GDS_TOP_CELLS", tops)
print("GDS_CELL_COUNT", layout.cells)
print("GDS_LAYER_COUNT", len(layout.layer_indices()))
print("GDS_EMPTY_CELLS", empty)
if "gcd" not in tops or empty:
    raise SystemExit(2)
